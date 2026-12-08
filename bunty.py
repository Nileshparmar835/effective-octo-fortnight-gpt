"""Build Claude connector requests and import completed ElevenLabs takes offline."""

import argparse, hashlib, json, re, subprocess, wave
from pathlib import Path
import numpy as np

BUNTY = "7b9mYhmnp0y2qSH1FnBL"
SR = 24000
MODELS = {"eleven_v4", "eleven_v3", "eleven_multilingual_v2"}
PROVIDER = "elevenlabs-connector"


def requests(spec):
    if spec.get("provider") != PROVIDER or spec.get("voice") != BUNTY:
        raise ValueError(
            "Set provider to elevenlabs-connector and use the configured Bunty ID"
        )
    if any(v != BUNTY for v in spec.get("actors", {}).values()):
        raise ValueError("Bunty mode requires a single voice ID")
    model = spec.get("model_id", "eleven_v3")
    if model not in MODELS:
        raise ValueError("Unsupported connector model")
    directions = spec.get("performance", {})
    rows = spec["scenes"]
    keys = {r[0] for r in rows}
    if not rows or len(keys) != len(rows) or set(directions) - keys:
        raise ValueError("Check unique scene IDs and performance keys")
    items = []
    for i, (key, _, caption, rate, _) in enumerate(rows):
        if (
            not re.fullmatch(r"[a-zA-Z0-9_-]+", key)
            or not caption.strip()
            or any(c in caption for c in "[]<>\r\n")
        ):
            raise ValueError(f"Check ID or remove directions from caption {key!r}")
        note = directions.get(key, {})
        spoken = note.get("spoken", caption).strip()
        if not spoken or any(c in spoken for c in "[]<>\r\n"):
            raise ValueError("Put acting cues in tag, not spoken text")
        tag = note.get("tag", "").strip()
        if tag and not re.fullmatch("[a-zA-Z][a-zA-Z -]{0,35}", tag):
            raise ValueError(f"Invalid tag in {key}")
        if model == "eleven_multilingual_v2":
            tag = ""
        text = (f"[{tag}] " if tag else "") + spoken
        pause = note.get("pause", 0.85 if i == len(rows) - 1 else 0.16)
        if not 0 <= pause <= 3 or not 0.75 <= rate <= 1.2:
            raise ValueError(f"Check rate/pause on {key}")
        payload = dict(
            voice_id=BUNTY,
            model_id=model,
            text=text,
            speed=rate,
            stability=0.5,
            language="hi",
        )
        digest = hashlib.sha256(
            json.dumps([payload, caption], sort_keys=True, ensure_ascii=False).encode()
        ).hexdigest()[:12]
        items.append(
            dict(
                shot=key,
                caption=caption,
                request=payload,
                pause=pause,
                stem=f"{key}-{digest}",
            )
        )
    return items


def plan(path):
    spec = json.loads(path.read_text(encoding="utf8"))
    items = requests(spec)
    folder = path.parent / "takes"
    folder.mkdir(exist_ok=True)
    (folder / "requests.json").write_text(
        json.dumps(items, ensure_ascii=False, indent=2), encoding="utf8"
    )
    print(folder / "requests.json")
    return items


def decode(path):
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(path),
            "-map",
            "0:a:0",
            "-ac",
            "1",
            "-ar",
            str(SR),
            "-f",
            "f32le",
            "-",
        ]
    )
    a = np.frombuffer(raw, dtype="<f4")
    if (
        len(a) < SR * 0.18
        or not np.isfinite(a).all()
        or np.sqrt(np.mean(a * a)) < 0.0005
    ):
        raise ValueError(f"Silent or unusable take {path.name}")
    return a


def timing(caption, a, sidecar):
    tokens = caption.split()
    duration = len(a) / SR
    if sidecar.is_file():
        marks = json.loads(sidecar.read_text(encoding="utf8"))
        if [m["text"] for m in marks] != tokens:
            raise ValueError("Timing text differs from captions")
        last = 0
        for m in marks:
            if not last <= m["start"] < m["end"] <= duration + 0.001:
                raise ValueError("Invalid timing interval")
            last = m["end"]
        return marks, "provided"
    # Distribute approximate word lengths across voiced windows, avoiding long pauses.
    blocks = np.pad(a, (0, (-len(a)) % 240)).reshape(-1, 240)
    power = np.sqrt(np.mean(blocks**2, axis=1))
    active = np.flatnonzero(power > max(0.0002, power.max() * 0.03))
    if len(active) < len(tokens):
        raise ValueError("Too little speech for the caption")
    weights = np.array([max(2, len(w.strip(".,!?"))) for w in tokens])
    boundaries = np.r_[
        0,
        np.rint(
            np.cumsum(weights) / weights.sum() * (len(active) - len(tokens))
        ).astype(int)
        + np.arange(1, len(tokens) + 1),
    ]
    return [
        dict(
            text=w,
            start=float(active[l]) * 0.01,
            end=min(duration, float(active[r - 1] + 1) * 0.01),
        )
        for w, l, r in zip(tokens, boundaries[:-1], boundaries[1:])
    ], "estimated"


def prepare(path):
    items = plan(path)
    assemble(
        path,
        items,
        path.parent / "takes",
        "connector",
        "Requested Bunty " + BUNTY + " | " + items[0]["request"]["model_id"],
    )


def assemble(path, items, folder, delivery, description):
    streams = []
    beats = []
    words = []
    report = []
    cursor = 0
    for i, item in enumerate(items):
        base = folder / item["stem"]
        files = [
            base.with_suffix(ext)
            for ext in (".wav", ".mp3", ".m4a", ".flac", ".ogg")
            if base.with_suffix(ext).is_file()
        ]
        if len(files) != 1:
            raise ValueError(
                f"Expected one audio file for {base}. Check the {delivery} takes."
            )
        clip = decode(files[0])
        marks, method = timing(item["caption"], clip, base.with_suffix(".words.json"))
        offset = cursor / SR
        words.extend(
            dict(text=m["text"], start=offset + m["start"], end=offset + m["end"])
            for m in marks
        )
        pause = round(item["pause"] * SR)
        beats.append(
            dict(
                id=str(i + 1),
                start=offset,
                speech_end=(cursor + len(clip)) / SR,
                pause=pause / SR,
                text=item["caption"],
                delivery=delivery,
                speed=item["request"]["speed"],
            )
        )
        streams.extend([clip, np.zeros(pause, dtype=np.float32)])
        cursor += len(clip) + pause
        report.append(
            f"{item['shot']}  {len(clip)/SR:.3f}s  {method} word timing  {files[0].name}"
        )
    out = path.parent / "build"
    out.mkdir(exist_ok=True)
    a = np.concatenate(streams)
    a *= 0.86 / np.max(np.abs(a))
    with wave.open(str(out / "narration.wav"), "wb") as f:
        f.setparams((1, 2, SR, 0, "NONE", ""))
        f.writeframes((a * 32767).astype("<i2").tobytes())
    for name, data in (("beats", beats), ("words", words)):
        (out / (name + ".json")).write_text(
            json.dumps(data, indent=2, ensure_ascii=False), encoding="utf8"
        )
    (out / "VoiceReport.txt").write_text(
        description + "\n" + "\n".join(report) + "\n",
        encoding="utf8",
    )
    print(f"Imported {len(items)} takes, {cursor/SR:.2f} seconds")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("lesson", type=Path)
    parser.add_argument("--import-audio", action="store_true")
    args = parser.parse_args()
    (prepare if args.import_audio else plan)(args.lesson)
