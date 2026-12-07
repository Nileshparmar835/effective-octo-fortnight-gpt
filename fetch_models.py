"""Download only the two pinned voice assets and verify their SHA-256 digests."""

from pathlib import Path
import hashlib
import shutil
import tempfile
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent / "models"
URL = "https://raw.githubusercontent.com/Nileshparmar835/fictional-funicular/97e2b33427c381455617476b348e61a3a5104bbb/project/models/"
ASSETS = {
    "kokoro-v1.0.int8.onnx": "6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb",
    "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
}


def fetch():
    ROOT.mkdir(exist_ok=True)
    for name, digest in ASSETS.items():
        target = ROOT / name
        if target.exists():
            if hashlib.sha256(target.read_bytes()).hexdigest() != digest:
                raise ValueError(f"Unexpected file at {target}. Move it aside first.")
            continue
        with tempfile.TemporaryDirectory(dir=ROOT) as folder:
            temp = Path(folder) / name
            with urlopen(URL + name, timeout=120) as src, temp.open("wb") as dest:
                shutil.copyfileobj(src, dest)
            if hashlib.sha256(temp.read_bytes()).hexdigest() != digest:
                raise ValueError(f"Checksum failed for {name}")
            temp.replace(target)
        print("Verified", name)


if __name__ == "__main__":
    fetch()
