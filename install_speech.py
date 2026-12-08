"""Prepare local speech weights. Only --download allows network access."""

from pathlib import Path
import subprocess
import argparse, hashlib, json, tempfile, concurrent.futures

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


PART_SIZE = 48 * 1024**2


def restore(path, meta):
    """Publish a complete verified file atomically. Leave Git parts untouched."""
    size = meta["size"]
    if size <= PART_SIZE:
        raise FileNotFoundError(f"Restore the missing tracked file from Git: {path}")
    with tempfile.NamedTemporaryFile(
        dir=path.parent, prefix=".joining-", delete=False
    ) as out:
        tmp = Path(out.name)
    try:
        h = hashlib.sha256()
        with tmp.open("wb") as out:
            for i, offset in enumerate(range(0, size, PART_SIZE)):
                part = path.with_name(path.name + f".part-{i:03d}")
                if not part.is_file() or part.stat().st_size != min(
                    PART_SIZE, size - offset
                ):
                    raise ValueError(
                        f"Restore missing or truncated part from Git: {part}"
                    )
                with part.open("rb") as src:
                    for block in iter(lambda: src.read(4 * 1024**2), b""):
                        h.update(block)
                        out.write(block)
        if h.hexdigest() != meta["digest"]:
            raise ValueError(f"Corrupt model parts for {path}. Restore them from Git.")
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def download_file(spec, file, path, meta):
    """Resume a pinned upstream file and publish it only after verification."""
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".partial")
    url = f"https://huggingface.co/{spec['repo']}/resolve/{spec['revision']}/{file}"
    if not part.exists() or part.stat().st_size < meta["size"]:
        print("Downloading", file, flush=True)
        subprocess.run([
            "curl", "-q", "-fLsS", "--proto", "=https", "--proto-redir", "=https",
            "--retry", "3", "--connect-timeout", "30", "--speed-limit", "1024",
            "--speed-time", "120", "-C", "-", "-o", str(part), url,
        ], check=True)
    if not valid(part, meta):
        part.unlink(missing_ok=True)
        raise ValueError(f"Integrity check failed for {file}. Retry setup.")
    part.replace(path)


def install(name, check=False, *, download=False):
    if check and download:
        raise ValueError("Verification must run offline")
    if name == "maya2":
        for dep in ("mimi", "ecapa"):
            install(dep, check, download=download)
    spec = MODELS[name]
    base = ROOT / "models" / name

    def one(item):
        file, meta = item
        path = base / file
        if valid(path, meta):
            return
        if path.exists():
            raise ValueError(
                f"Invalid file. Move it aside and rerun setup: {path}"
            )
        if name != "supertonic3":
            if not download:
                raise FileNotFoundError(
                    f"Missing {path}. Run python install_speech.py maya2 --download online."
                )
            download_file(spec, file, path, meta)
            return
        if check:
            raise ValueError(
                f"Missing {path}. Run python install_speech.py {name} locally."
            )
        print("Reassembling", name, file, flush=True)
        restore(path, meta)

    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(one, spec["files"].items()))
    print("Verified", name, len(spec["files"]), "files")
    return base


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("models", nargs="+", choices=list(MODELS))
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--download", action="store_true", help="Fetch missing Maya assets from Hugging Face")
    mode.add_argument("--check", action="store_true", help="Offline verification only")
    args = ap.parse_args()
    for name in args.models:
        install(name, args.check, download=args.download)
