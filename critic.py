"""Extract actual encoded starts, midpoints and exits with reproducible frame numbers."""

import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
from art import font
import numpy as np


def inspect(folder, video=None):
    out = folder / "build"
    if video is None:
        video = out / "video.mp4"
    beats = json.loads((out / "beats.json").read_text())
    spec = json.loads((folder / "lesson.json").read_text(encoding="utf8"))
    shots = spec["scenes"]
    ends = [b["start"] for b in beats[1:]] + [
        beats[-1]["speech_end"] + beats[-1]["pause"]
    ]
    frames = {}
    for i, (b, e) in enumerate(zip(beats, ends, strict=True)):
        for j, q in enumerate((0.05, 0.5, 0.95)):
            n = round((b["start"] + (e - b["start"]) * q) * 30)
            frames[n] = (i, j)
    if len(frames) != len(shots) * 3:
        raise ValueError("Shots too short for review")
    expr = "+".join(f"eq(n\\,{n})" for n in sorted(frames))
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        str(video),
        "-vf",
        f"select={expr},scale=198:352",
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
    ]
    raw = subprocess.check_output(cmd)
    if len(raw) != len(frames) * 198 * 352 * 3:
        raise ValueError("Review frame count mismatch")
    board = Image.new("RGB", (1212, 390 * ((len(shots) + 1) // 2)), "#101C30")
    d = ImageDraw.Draw(board)
    warnings = []
    last = None
    for (n, (i, j)), pixels in zip(
        sorted(frames.items()),
        np.frombuffer(raw, dtype=np.uint8).reshape(-1, 352, 198, 3),
        strict=True,
    ):
        x = (i % 2 * 3 + j) * 202
        y = i // 2 * 390
        board.paste(Image.fromarray(pixels), (x, y))
        d.text(
            (x + 4, y + 354), f"{shots[i][0][:12]}  f{n}", font=font(15), fill="#F8EDD0"
        )
        if pixels.std() < 3:
            warnings.append(f"Flat sample at {n}")
        if last is not None and j and np.mean(abs(pixels.astype(float) - last)) < 0.35:
            warnings.append(f"Check for stillness at {n}")
        last = pixels
    board.save(out / "review.jpg", quality=93)
    (out / "review.json").write_text(
        json.dumps({"sample_frames": sorted(frames), "inspect": warnings}, indent=2)
    )
    return warnings


if __name__ == "__main__":
    print(inspect(Path(sys.argv[1])))
