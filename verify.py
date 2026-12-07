"""Check encoded media, timing, caption completeness and full-stream decoding."""

import json, subprocess, sys, wave, re
from pathlib import Path
import numpy as np


def verify(folder, candidate=None):
    out = folder / "build"
    mp4 = candidate or out / "video.mp4"
    probe = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(mp4)]
        )
    )
    v, a = [
        next(s for s in probe["streams"] if s["codec_type"] == kind)
        for kind in ("video", "audio")
    ]
    assert (
        v["width"],
        v["height"],
        v["r_frame_rate"],
        v["codec_name"],
        a["codec_name"],
    ) == (1080, 1920, "30/1", "h264", "aac")
    assert abs(float(v["duration"]) - float(a["duration"])) < 0.1
    with wave.open(str(out / "narration.wav")) as f:
        y = np.frombuffer(f.readframes(f.getnframes()), dtype="<i2").astype(float)
        assert abs(len(y) / f.getframerate() - float(v["duration"])) < 0.1
        assert 1000 < np.max(abs(y)) < 32767
    script = json.loads((folder / "lesson.json").read_text(encoding="utf8"))["scenes"]
    blocks = (out / "captions.srt").read_text(encoding="utf8").strip().split("\n\n")
    assert (
        " ".join(b.splitlines()[2] for b in blocks).split()
        == " ".join(row[2] for row in script).split()
    )
    prev = "00:00:00,000"
    for b in blocks:
        start, end = b.splitlines()[1].split(" --> ")
        assert prev <= start < end, b
        prev = end
    subprocess.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", str(mp4), "-f", "null", "-"],
        check=True,
    )
    print(
        "Verified", v["duration"], "s,", v["nb_frames"], "frames,", len(blocks), "cues"
    )


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
