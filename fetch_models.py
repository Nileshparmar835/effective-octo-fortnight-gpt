"""Verify the bundled Kokoro assets offline. Retains the original setup command."""
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "models"
ASSETS = {
    "kokoro-v1.0.int8.onnx": "6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb",
    "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
}


def fetch():
    for name, expected in ASSETS.items():
        path = ROOT / name
        if not path.is_file():
            raise FileNotFoundError(
                f"Missing {path}. From the repository root run git restore -- models/{name} "
                "or extract it from a fresh project ZIP."
            )
        digest = hashlib.sha256()
        with path.open('rb') as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b''):
                digest.update(chunk)
        if digest.hexdigest() != expected:
            raise ValueError(
                f"Checksum failed for {path}. Move the suspect file aside, "
                f"then run git restore -- models/{name} from the repository root."
            )
        print("Verified", name)


if __name__ == "__main__":
    fetch()
