"""Narration-clocked character films and frame review."""

import os, wave, importlib.util, math, json, sys, subprocess
from pathlib import Path
from bisect import bisect_right
import numpy as np
from PIL import Image, ImageDraw
from render import captions, stamp, mix
from art import font
from stage3d import Stage
from verify import verify


def soundtrack(out, beats, rows):
    mix(out, beats)
    with wave.open(str(out / "mix.wav")) as f:
        sr = f.getframerate()
        y = np.frombuffer(f.readframes(f.getnframes()), "<i2") / 32768.0
    rng = np.random.default_rng(10)

    def sound(at, hz, secs, amp, slide=0, noise=0):
        i = round(at * sr)
        v = y[i : i + round(sr * secs)]
        t = np.arange(len(v)) / sr
        env = (1 - np.exp(-160 * t)) * np.exp(-5 * t / secs)
        v += (
            amp
            * env
            * (
                np.sin(2 * np.pi * (hz * t + slide * t * t / 2))
                + noise * rng.normal(size=len(t))
            )
        )

    for i, b in enumerate(beats):
        a = b["start"]
        dt = b["speech_end"] - a + b["pause"]
        key = rows[i][0]
        if key == "race":
            sound(a + dt * 0.47, 1050, 0.31, 0.033, -450)
            sound(a + dt * 0.87, 675, 0.31, 0.042, 630)
        if key == "answer":
            sound(a + 0.14, 659, 0.45, 0.019)
            sound(a + 0.3, 988, 0.56, 0.021)
        if key == "walk":
            for j in range(4):
                sound(a + 0.18 + 0.46 * j, 97, 0.15, 0.052, -140, 0.06)
        if key == "place":
            sound(a + dt * 0.56, 883, 0.35, 0.036)
            sound(a + dt * 0.56, 1234, 0.25, 0.024)
            sound(a + dt * 0.975, 98, 0.39, 0.071, -83, 0.12)
        if key == "think":
            sound(a + 0.8 * dt, 330, 0.93, 0.024, 1120, 0.19)
        if key == "compress":
            for j in range(4):
                sound(a + 0.19 + 1.19 * j, 73, 0.53, 0.041, -33, 0.06)
        if key == "realize":
            for j, hz in enumerate([523, 659, 784, 1047]):
                sound(a + j * 0.104, hz, 0.92, 0.026)
    with wave.open(str(out / "mix.wav"), "wb") as f:
        f.setparams((1, 2, sr, 0, "NONE", ""))
        f.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())


def film(path, full=False):
    out = path.parent / "build"
    spec = json.loads(path.read_text(encoding="utf8"))
    rows = spec["scenes"]
    import direction

    plan = direction.read(path, spec)
    m = importlib.util.spec_from_file_location("filmshots", path.with_name("scenes.py"))
    scene = importlib.util.module_from_spec(m)
    m.loader.exec_module(scene)
    beats, words = [
        json.loads((out / (n + ".json")).read_text()) for n in ("beats", "words")
    ]
    starts = [b["start"] for b in beats]
    ends = starts[1:] + [beats[-1]["speech_end"] + beats[-1]["pause"]]
    if plan:
        direction.timed_script(out, spec, plan, beats, ends, words)
    cues = captions(
        words,
        beats,
        rows,
        spec.get("pronounce"),
        literal=spec.get("provider") in {"elevenlabs-connector", "supertonic3", "maya2"},
    )
    if not all(a < b for a, b, _ in cues):
        raise ValueError("Repair caption alignment before encoding")
    (out / "captions.srt").write_text(
        "".join(
            f"{i+1}\n{stamp(a)} --> {stamp(b)}\n{line}\n\n"
            for i, (a, b, line) in enumerate(cues)
        ),
        encoding="utf8",
    )
    with wave.open(str(out / "narration.wav")) as f:
        sr = f.getframerate()
        y = np.frombuffer(f.readframes(f.getnframes()), "<i2") / 32768.0
    stage = Stage()

    def frame(t):
        i = bisect_right(starts, t) - 1
        p = (t - starts[i]) / (ends[i] - starts[i])
        voice = y[max(0, int(sr * (t - 0.022))) : int(sr * (t + 0.031))]
        mouth = min(1, float(np.mean(abs(voice))) * 14) if len(voice) else 0.0
        if plan:
            shot = plan["shots"][rows[i][0]]
            stage.light = shot.get("light", plan["sets"][shot["set"]]["light"])
            stage.assets = plan["assets"]
            stage.camera = direction.camera(shot, p)
            stage.direction = shot
        im = scene.shot(stage, rows[i][0], p, t, mouth)
        if im.size != (1080, 1920) or im.mode != "RGB":
            raise ValueError("Shot must return 1080x1920 RGB")

        for a, b, line in cues:
            if a <= t < b:
                d = ImageDraw.Draw(im)
                sz = 69
                while font(sz).getlength(line) > 920:
                    sz -= 2
                d.text(
                    (
                        540,
                        (
                            shot["caption_y"]
                            if plan
                            else (
                                1645
                                if rows[i][0]
                                in (
                                    "air",
                                    "boil",
                                    "compress",
                                    "release",
                                    "drop",
                                    "loop",
                                )
                                else 1510
                            )
                        ),
                    ),
                    line,
                    anchor="mm",
                    font=font(sz),
                    fill="#FFFAE8",
                    stroke_width=9,
                    stroke_fill="#101828",
                )
                break
        return im

    def sheet(samples, name, cols):
        board = Image.new(
            "RGB", (cols * 276, math.ceil(len(samples) / cols) * 486), "#0F202F"
        )
        for j, t in enumerate(samples):
            im = frame(t)
            board.paste(
                im.resize((270, 480)), (3 + j % cols * 276, 3 + j // cols * 486)
            )
        board.save(out / name, quality=94)

    sheet([a + 0.59 * (b - a) for a, b in zip(starts, ends)], "preview.jpg", 4)
    if not full:
        sheet(
            [a + q * (b - a) for a, b in zip(starts, ends) for q in (0.04, 0.46, 0.94)],
            "motion.jpg",
            6,
        )
        return
    soundtrack(out, beats, rows)
    temp = out / "rendering.mp4"
    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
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
        "loudnorm=I=-16:TP=-1.6:LRA=8",
        "-ar",
        "48000",
        "-c:a",
        "aac",
        "-b:a",
        "160k",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-preset",
        "veryfast",
        "-crf",
        "17",
        "-threads",
        "4",
        "-movflags",
        "+faststart",
        str(temp),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for n in range(math.ceil(ends[-1] * 30)):
            if n % 120 == 0:
                print("frame", n, flush=True)
            proc.stdin.write(frame(n / 30).tobytes())
    if proc.returncode:
        raise RuntimeError("ffmpeg failed")
    from audit import audit

    audit(temp)
    verify(path.parent, temp)
    if plan:
        from critic import inspect

        for warning in inspect(path.parent, temp):
            print(warning)
    temp.replace(out / "video.mp4")


if __name__ == "__main__":
    film(Path(sys.argv[1]), "--full" in sys.argv)
