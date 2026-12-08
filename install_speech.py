"""Explicit, resumable installation of revision-pinned voice assets."""

from pathlib import Path
import argparse, hashlib, json, shutil, subprocess, concurrent.futures

ROOT = Path(__file__).resolve().parent
MODELS = json.loads((ROOT / "speech_models.json").read_text(encoding="utf8"))


def valid(path, meta):
    if not path.is_file() or path.stat().st_size != meta["size"]:
        return False
    h = (
        hashlib.sha256()
        if len(meta["digest"]) == 64
        else hashlib.sha1(f"blob {meta['size']}\0".encode())
    )
    with path.open("rb") as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest() == meta["digest"]


def install(name, check=False):
    if name == "maya2":
        for dep in ("mimi", "ecapa"):
            install(dep, check)
    spec = MODELS[name]
    base = ROOT / "models" / name

    def one(item):
        file, meta = item
        path = base / file
        if valid(path, meta):
            return
        if check:
            raise ValueError(
                f"Missing or invalid {path}. Run python install_speech.py {name} online."
            )
        if path.exists():
            raise ValueError(f"Move the modified file aside first: {path}")
        path.parent.mkdir(exist_ok=True, parents=True)
        part = path.with_name(path.name + ".part")
        if (
            part.exists()
            and part.stat().st_size >= meta["size"]
            and not valid(part, meta)
        ):
            part.unlink()
        if not valid(part, meta):
            print("Fetching", name, file, flush=True)
            url = f"https://huggingface.co/{spec['repo']}/resolve/{spec['revision']}/{file}"
            subprocess.run(
                [
                    "curl",
                    "-q",
                    "-fLsS",
                    "--retry",
                    "3",
                    "--connect-timeout",
                    "30",
                    "--speed-limit",
                    "1024",
                    "--speed-time",
                    "120",
                    "-C",
                    "-",
                    "-o",
                    str(part),
                    url,
                ],
                check=True,
            )
        if not valid(part, meta):
            raise ValueError(f"Integrity check failed for {file}")
        part.replace(path)

    if not check and not shutil.which("curl"):
        raise RuntimeError("Install curl first.")
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(one, spec["files"].items()))
    print("Verified", name, len(spec["files"]), "files")
    return base


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("models", nargs="+", choices=list(MODELS))
    ap.add_argument("--check", action="store_true", help="Offline verification only")
    args = ap.parse_args()
    for name in args.models:
        install(name, args.check)
