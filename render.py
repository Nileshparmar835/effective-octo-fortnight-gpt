import json, sys, subprocess, importlib.util, math, wave
from art import *
import numpy as np
from bisect import bisect_right

FPS = 30


def stamp(t):
    m, ms = divmod(round(t * 1000), 1000)
    m, s = divmod(m, 60)
    h, m = divmod(m, 60)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def mix(out, beats):
    with wave.open(str(out / "narration.wav")) as f:
        sr = f.getframerate()
        y = np.frombuffer(f.readframes(f.getnframes()), dtype="<i2") / 32768.0

    def note(at, hz, amp, length):
        start = int(at * sr)
        v = y[start : start + int(sr * length)]
        t = np.arange(len(v)) / sr
        v += (
            amp
            * (1 - np.exp(-t * 90))
            * np.exp(-5 * t / length)
            * np.sin(2 * pi * hz * t)
        )

    for j, at in enumerate(np.arange(0, len(y) / sr - 1, 0.4)):
        chord = [
            (196, 247, 294, 370),
            (165, 196, 247, 294),
            (131, 165, 196, 247),
            (147, 185, 220, 294),
        ][j // 8 % 4]
        if j % 8 == 0:
            note(at, chord[0], 0.018, 2.4)
        if j % 8 in (0, 3, 5, 7):
            note(at, 2 * chord[[1, 3, 2, 1][j % 4]], 0.009, 1)
    for b in beats[1:]:
        note(b["start"], 740, 0.024, 0.18)
        note(b["start"] + 0.06, 988, 0.018, 0.22)
    with wave.open(str(out / "mix.wav"), "wb") as f:
        f.setparams((1, 2, sr, 0, "NONE", ""))
        f.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())


def captions(words, beats, rows, pronounce=None, literal=False):
    readings = {"AWS": "A W S", "EC2": "E C two", **(pronounce or {})}
    if literal:
        readings = {}
    cues = []
    for b, row in zip(beats, rows, strict=True):
        marks = [w for w in words if b["start"] <= w["start"] < b["speech_end"]]
        tokens = row[2].split()
        k = 0
        group = []
        for i, word in enumerate(tokens):
            if not group:
                at = marks[min(k, len(marks) - 1)]["start"]
            group.append(word)
            k += len(readings.get(word.strip("?,.!…"), word).split())
            if (
                len(group) >= 4
                or len(" ".join(group)) > 19
                or word.endswith((".", "?", "…", "!"))
                or i == len(tokens) - 1
            ):
                cues.append(
                    (
                        at,
                        min(
                            b["speech_end"] + 0.12,
                            marks[min(k - 1, len(marks) - 1)]["end"] + 0.15,
                        ),
                        " ".join(group),
                    )
                )
                group = []
    return [
        (a, min(b, cues[i + 1][0]) if i + 1 < len(cues) else b, v)
        for i, (a, b, v) in enumerate(cues)
    ]


def render(path, full=False):
    spec = json.loads(path.read_text(encoding="utf8"))
    rows = spec["scenes"]
    out = path.parent / "build"
    mod = importlib.util.spec_from_file_location("scenes", path.with_name("scenes.py"))
    scene = importlib.util.module_from_spec(mod)
    mod.loader.exec_module(scene)
    beats, words = [
        json.loads((out / (key + ".json")).read_text()) for key in ("beats", "words")
    ]
    cues = captions(words, beats, rows, spec.get("pronounce"))
    starts = [b["start"] for b in beats]
    ends = starts[1:] + [beats[-1]["speech_end"] + beats[-1]["pause"]]
    (out / "captions.srt").write_text(
        "".join(
            f"{i+1}\n{stamp(a)} --> {stamp(b)}\n{v}\n\n"
            for i, (a, b, v) in enumerate(cues)
        ),
        encoding="utf8",
    )

    def frame(t):
        i = max(0, bisect_right(starts, t) - 1)
        p = (t - starts[i]) / (ends[i] - starts[i])
        key, title, *_ = rows[i]
        s = Stage(t, ["#CBEFF6", "#FFEDC9", "#DCF5E3"][i % 3])
        s.dot(540, 900, 472, white)
        for j in range(8):
            a = j * pi / 4 + 0.05 * sin(t)
            s.dot(540 + 472 * cos(a), 900 + 472 * sin(a), 12, orange if j % 2 else blue)
        s.box(540, 168, 415, 75, ink, 37)
        s.label(540, 165, "HOW IT WORKS", 38, mint)
        s.label(540, 316, title, 94, width=966)
        scene.draw(s, key, p)
        for a, b, line in cues:
            if a - 0.02 <= t < b:
                s.box(540, 1532, min(994, font(62).getlength(line) + 100), 136, ink, 42)
                s.label(540, 1527, line, 62, white, 914)
                break
        s.box(540, 1700, 880, 14, white, 7)
        w = max(15, 880 * t / ends[-1])
        s.box(100 + w / 2, 1700, w, 14, ink, 7)
        return s.im

    board = Image.new("RGB", (4 * 278, math.ceil(len(rows) / 4) * 490), ink)
    for i, (a, b) in enumerate(zip(starts, ends)):
        board.paste(
            frame(a + 0.55 * (b - a)).resize((270, 480)),
            (i % 4 * 278 + 4, i // 4 * 490 + 5),
        )
    board.save(out / "preview.jpg", quality=93)
    if not full:
        return
    mix(out, beats)
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1080x1920",
        "-r",
        "30",
        "-i",
        "-",
        "-i",
        str(out / "mix.wav"),
        "-af",
        "loudnorm=I=-16:TP=-1.5:LRA=8",
        "-ar",
        "48000",
        "-c:a",
        "aac",
        "-b:a",
        "160k",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-threads",
        "5",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "17",
        "-movflags",
        "+faststart",
        str(out / "video.mp4"),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for n in range(math.ceil(ends[-1] * FPS)):
            proc.stdin.write(frame(n / FPS).tobytes())
    if proc.returncode:
        raise RuntimeError("Encoder failed")


if __name__ == "__main__":
    render(Path(sys.argv[1]), "--full" in sys.argv)
