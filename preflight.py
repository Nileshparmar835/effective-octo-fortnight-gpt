"""Fast checks for editable 3D lessons before any synthesis."""

import ast, json, shutil
from pathlib import Path
from urllib.parse import urlparse


def check(path):
    spec = json.loads(path.read_text(encoding="utf8"))
    for program in ("ffmpeg", "ffprobe"):
        if not shutil.which(program):
            raise FileNotFoundError(f"Install {program} and add it to PATH")
    if spec.get("provider") == "elevenlabs-connector":
        from bunty import requests

        requests(spec)
    if spec.get("provider") in {"supertonic3", "maya2"}:
        from offline_voice import plan

        plan(spec)
    rows = spec["scenes"]
    if not rows or not spec["voice"].strip():
        raise ValueError("Missing narration or scenes")
    seen = set()
    for i, row in enumerate(rows, 1):
        if len(row) != 5:
            raise ValueError(f"Scene {i} needs five fields")
        key, heading, line, speed, ref = row
        if not key or key in seen:
            raise ValueError(f"Duplicate or empty shot ID at {i}")
        seen.add(key)
        if not heading.strip() or not line.strip() or len(line.split()) > 38:
            raise ValueError(f"Write a short spoken beat for scene {i}")
        if not 0.75 <= speed <= 1.3:
            raise ValueError(f"Check rate for {key}")
        url = urlparse(spec["sources"].get(ref, ""))
        if url.scheme != "https" or not url.hostname:
            raise ValueError(f"Check evidence for {key}")
    if set(spec.get("actors", {})) - seen:
        raise ValueError("Speaker override has no matching shot")
    code = path.with_name("scenes.py").read_text(encoding="utf8")
    if "UNFINISHED_SHOT" in code:
        raise ValueError("Replace the placeholder geometry before production")
    if not any(
        isinstance(node, ast.FunctionDef) and node.name == "shot"
        for node in ast.parse(code).body
    ):
        raise ValueError("Missing shot function")
    if spec.get("production"):
        import direction

        direction.read(path, spec)
    return spec


if __name__ == "__main__":
    import sys

    print(check(Path(sys.argv[1]))["title"])
