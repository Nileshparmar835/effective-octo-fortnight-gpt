import json, sys, subprocess, re
from pathlib import Path


def prepare(path):
    lesson = json.loads(path.read_text(encoding="utf8"))
    if lesson.get("provider") in {"supertonic3", "maya2"}:
        from offline_voice import prepare as synthesize

        return synthesize(path)
    if lesson.get("provider", "kokoro") != "kokoro":
        raise ValueError("Use bunty.py --import-audio or make.py for connector takes")
    beats = []
    for i, (key, title, line, speed, ref) in enumerate(lesson["scenes"]):
        if not (
            key
            and title
            and line.strip()
            and 0.75 <= speed <= 1.3
            and lesson["sources"][ref].startswith("https://")
        ):
            raise ValueError(f"Check scene {i+1}")
        spoken = re.sub(r"\bAWS\b", "A W S", line).replace("EC2", "E C two")
        for label, reading in lesson.get("pronounce", {}).items():
            spoken = spoken.replace(label, reading)
        last = i == len(lesson["scenes"]) - 1
        beats.append(
            dict(
                id=str(i + 1),
                voice=lesson.get("actors", {}).get(key, lesson["voice"]),
                gap=0.22 if key in lesson.get("actors", {}) else 0.14,
                spoken=spoken,
                speed=speed,
                delivery="final" if last else "explain",
                contour=(
                    "fall"
                    if last
                    else "build" if key in lesson.get("actors", {}) else None
                ),
                pause=1.25 if last else 0.43 if line.endswith("?") else 0.24,
            )
        )
    if not beats:
        raise ValueError("Empty lesson")
    out = path.parent / "build"
    out.mkdir(exist_ok=True)
    film = out / "film.json"
    film.write_text(json.dumps(dict(narrator=dict(voice=lesson["voice"]), beats=beats)))
    subprocess.run(
        [
            sys.executable,
            str(Path(__file__).with_name("voice.py")),
            str(film),
            str(out),
        ],
        check=True,
    )


if __name__ == "__main__":
    prepare(Path(sys.argv[1]))
