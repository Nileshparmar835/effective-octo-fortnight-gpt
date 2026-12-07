"""Inspect every frame at thumbnail resolution and measure decoded audio."""

import subprocess as sp, json, re, sys
import numpy as np
from pathlib import Path


def audit(video):
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-xerror",
        "-i",
        str(video),
        "-vf",
        "scale=90:160:flags=area",
        "-pix_fmt",
        "gray",
        "-f",
        "rawvideo",
        "-",
    ]
    data = sp.check_output(cmd)
    frames = np.frombuffer(data, "u1").reshape(-1, 160, 90)
    meta = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(video)]
        )
    )
    v = next(x for x in meta["streams"] if x["codec_type"] == "video")
    count = int(v["nb_frames"])
    seconds = float(v["duration"])
    if count != len(frames) or abs(count / 30 - seconds) > 0.04:
        raise ValueError("Frame count / timestamp mismatch")
    flat = np.flatnonzero(frames.std((1, 2)) < 2)
    longest = streak = 0
    for a, b in zip(frames, frames[1:]):
        streak = streak + 1 if np.mean(abs(b.astype("i2") - a)) < 0.02 else 0
        longest = max(longest, streak)
    log = sp.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(video),
            "-af",
            "ebur128=peak=true",
            "-vn",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    ).stderr.split("Summary:")[-1]
    loud, peak = [
        float(re.search(p, log).group(1))
        for p in (r"I:\s+([-\d.]+) LUFS", r"Peak:\s+([-\d.]+) dBFS")
    ]
    results = dict(
        frames=count,
        seconds=seconds,
        flat_frames=len(flat),
        longest_near_static_run=longest,
        integrated_LUFS=loud,
        true_peak_dBTP=peak,
    )
    video.with_name("audit.json").write_text(json.dumps(results, indent=2))
    print(results)
    if len(flat) or longest >= 30 or not -20 <= loud <= -13 or peak > -0.8:
        raise ValueError("Inspect audit.json before delivery")


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
