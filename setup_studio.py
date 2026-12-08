"""First-run setup for Claude. Plain Git operations never run installers."""
import argparse
import os
import re
import subprocess
import sys
import venv

from fetch_models import fetch
from install_speech import ROOT, install


def compatible():
    if sys.platform != "linux" or not (3, 10) <= sys.version_info[:2] <= (3, 12):
        return False
    try:
        def smi(*args):
            return subprocess.check_output(
                ["nvidia-smi", *args], text=True, timeout=10, stderr=subprocess.DEVNULL
            )

        version = re.search(r"CUDA Version:\s*(\d+)\.(\d+)", smi())
        memory = smi("--query-gpu=memory.total", "--format=csv,noheader,nounits")
        return bool(
            version
            and tuple(map(int, version.groups())) >= (12, 8)
            and int(memory.splitlines()[0]) >= 7680
        )
    except (OSError, subprocess.SubprocessError, IndexError, ValueError):
        return False


def setup(mode):
    use_maya = mode == "maya" or (mode == "auto" and compatible())
    fetch()
    install("supertonic3")
    env = ROOT / ".venv"
    python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not python.exists():
        venv.create(env, with_pip=True)
    pip = [str(python), "-m", "pip", "install", "-r"]
    subprocess.run(pip + ["requirements-supertonic3.txt"], cwd=ROOT, check=True)
    if use_maya:
        print("Preparing Maya, Mimi and ECAPA (5.49 GB plus runtime packages)", flush=True)
        subprocess.run(pip + ["requirements-maya2.txt"], cwd=ROOT, check=True)
        install("maya2", download=True)
    else:
        print("CPU setup complete. Skipped Maya and CUDA packages.")
    print("Studio interpreter:", python)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["auto", "cpu", "maya"], default="auto")
    setup(parser.parse_args().mode)
