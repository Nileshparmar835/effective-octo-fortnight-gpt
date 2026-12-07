"""Expressive local Kokoro narration for a film.json: delivery presets, per-sentence contour, voice blends, timed captions.

  python voice.py film.json output
Writes narration.wav, words.json, beats.json, VoiceReport.txt. Run with the venv that has kokoro-onnx.
"""

import argparse, json, re, tempfile, wave
from pathlib import Path
import numpy as np
import onnxruntime as ort

ort.disable_telemetry_events()
from kokoro_onnx import Kokoro
from kokoro_onnx.sliding import token_edges
from duration_graph import timing_model

ROOT = Path(__file__).resolve().parent
MODELS = ROOT / "models"
SR = 24000
# delivery -> (speed, pause after, contour). Educational delivery presets.
DELIVERY = {
    "hook": (1.10, 0.16, None),
    "rush": (1.15, 0.18, None),
    "story": (1.06, 0.24, None),
    "setup": (1.02, 0.36, None),
    "reveal": (1.00, 0.40, "fall"),
    "confess": (0.97, 0.50, "fall"),
    "hit": (0.95, 0.55, None),
    "hold": (1.00, 0.55, None),
    "explain": (1.02, 0.28, None),
    "build": (1.04, 0.24, "build"),
    "final": (0.98, 2.10, "fall"),
}
# per-voice tuning: Kokoro voices read at different natural paces. speed_mul rescales every delivery speed so films keep the same rhythm.
PROFILES = {
    "am_michael": dict(speed_mul=1.0, gap=0.13),
    "af_nicole": dict(speed_mul=1.28, gap=0.17),
    "af_heart": dict(speed_mul=1.05, gap=0.14),
    "af_bella": dict(speed_mul=1.05, gap=0.14),
    "af_sarah": dict(speed_mul=1.08, gap=0.13),
    "af_sky": dict(speed_mul=1.05, gap=0.14),
    "hf_alpha": dict(speed_mul=1.0, gap=0.15),
    "hf_beta": dict(speed_mul=1.0, gap=0.15),
    "hm_omega": dict(speed_mul=1.0, gap=0.14),
    "hm_psi": dict(speed_mul=1.0, gap=0.14),
}


def profile(voice):
    """Weighted average of the profiles of every voice in a blend such as "af_nicole:0.6,af_heart:0.4"."""
    parts = [
        (x.split(":")[0].strip(), float(x.split(":")[1]) if ":" in x else 1.0)
        for x in voice.split(",")
    ]
    tot = sum(w for _, w in parts)
    d = dict(speed_mul=1.0, gap=0.13)
    return {k: sum(PROFILES.get(n, d)[k] * w for n, w in parts) / tot for k in d}


def sentences(text):
    parts = re.split(r"(?<=[.!?।])\s+", text.strip())
    return [p for p in parts if p]


def auto_delivery(row, i, n):
    if "delivery" in row:
        return row["delivery"]
    words = len(row["spoken"].split())
    sents = sentences(row["spoken"])
    if i == 0:
        return "hook"
    if i == n - 1:
        return "final"
    if words <= 3:
        return "hit"
    if len(sents) >= 3 and all(len(s.split()) <= 7 for s in sents):
        return "rush"
    if row["spoken"].rstrip().endswith("?"):
        return "setup"
    return "story"


def style_for(engine, spec, ntok):
    if ":" not in spec and "," not in spec:
        return engine._style_for(engine.get_voice_style(spec), ntok)
    mix = None
    for part in spec.split(","):
        name, w = (part.split(":") + ["1"])[:2]
        s = engine.get_voice_style(name.strip()) * float(w)
        mix = s if mix is None else mix + s
    return engine._style_for(
        mix / sum(float(p.split(":")[1]) if ":" in p else 1 for p in spec.split(",")),
        ntok,
    )


def align_labels(labels, groups):
    """Spread caption words over phoneme groups when counts differ (names, numbers, contractions)."""
    if len(labels) == len(groups):
        return labels
    if len(labels) > len(groups):  # merge caption words onto groups proportionally
        out = [[] for _ in groups]
        for k, w in enumerate(labels):
            out[min(len(groups) - 1, int(k * len(groups) / len(labels)))].append(w)
        return [" ".join(o) for o in out]
    return labels + [""] * (len(groups) - len(labels))


def render_take(engine, session, spoken, speed, voice, caption=None, lang="en-us"):
    phones = engine.tokenizer.phonemize(spoken, lang)
    groups = phones.split()
    labels = align_labels((caption or spoken).split(), groups)
    tokens = engine.tokenizer.tokenize(phones)
    if len(tokens) > 500:
        raise ValueError("Line too long for one take, split it at a breath: " + spoken)
    key = engine._tokens_input
    args = {
        key: np.array([[0, *tokens, 0]], dtype=engine._input_dtypes[key]),
        "style": style_for(engine, voice, len(tokens)),
        "speed": np.array([speed], dtype=engine._input_dtypes["speed"]),
    }
    raw, durations = session.run(None, args)
    y = raw.ravel()
    edges = token_edges(durations.ravel(), len(y))[1:]
    active = np.flatnonzero(abs(y) > 0.003)
    if not len(active):
        raise ValueError("Silent take: " + spoken)
    lo = max(0, active[0] - 650)
    hi = min(len(y), active[-1] + 1200)
    y = y[lo:hi].copy()
    y[:72] *= np.linspace(0, 1, 72)
    y[-72:] *= np.linspace(1, 0, 72)
    marks = []
    i = 0
    for label, group in zip(labels, groups):
        j = i + len(engine.tokenizer.tokenize(group))
        if label:
            marks.append(
                dict(
                    text=label,
                    start=float(np.clip(edges[i] - lo, 0, len(y))) / SR,
                    end=float(np.clip(edges[j] - lo, 0, len(y))) / SR,
                )
            )
        i = j + 1
    return y, marks


def contour_speeds(kind, n, base):
    if n == 1 or not kind:
        return [base] * n
    if kind == "build":
        return [base * (1 + 0.06 * k / (n - 1)) for k in range(n)]
    if kind == "fall":
        return [base * (1.02 if k < n - 1 else 0.95) for k in range(n)]
    if kind == "punch":
        return [base * (1.04 if k < n - 1 else 0.93) for k in range(n)]
    return [base] * n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("film", type=Path)
    ap.add_argument("folder", type=Path)
    a = ap.parse_args()
    film = json.loads(a.film.read_text())
    beats_in = film["beats"]
    narr = film.get("narrator", {})
    lang = narr.get("lang", "en-us")
    default_voice = narr.get(
        "voice", "hf_alpha" if lang.startswith("hi") else "am_michael"
    )
    pieces = []
    words = []
    beats = []
    n = 0
    report = []
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 3
    opts.inter_op_num_threads = 1
    with tempfile.TemporaryDirectory() as tmp:
        timed = Path(tmp) / "timed.onnx"
        timing_model(MODELS / "kokoro-v1.0.int8.onnx", timed)
        sess = ort.InferenceSession(
            str(timed), sess_options=opts, providers=["CPUExecutionProvider"]
        )
        engine = Kokoro.from_session(sess, str(MODELS / "voices-v1.0.bin"))
        for i, row in enumerate(beats_in):
            dname = auto_delivery(row, i, len(beats_in))
            sp0, pa0, contour = DELIVERY[dname]
            prof = profile(row.get("voice", default_voice))
            speed = min(1.5, row.get("speed", sp0) * prof["speed_mul"])
            pause = row.get("pause", pa0)
            contour = row.get("contour", contour)
            voice = row.get("voice", default_voice)
            caption = row.get("caption", row["spoken"])
            sents = (
                sentences(row["spoken"])
                if (contour and not row.get("whole"))
                else [row["spoken"]]
            )
            caps = (
                [caption] if len(sents) == 1 else sents
            )  # per-sentence takes use sentence text as captions
            speeds = contour_speeds(contour, len(sents), speed)
            ys = []
            ms = []
            off = 0
            for si, (st, cp, spd) in enumerate(zip(sents, caps, speeds)):
                y, marks = render_take(engine, sess, st, spd, voice, cp, lang)
                ms.extend(
                    dict(
                        text=m["text"],
                        start=m["start"] + off / SR,
                        end=m["end"] + off / SR,
                    )
                    for m in marks
                )
                ys.append(y)
                off += len(y)
                if si < len(sents) - 1:
                    gap = np.zeros(
                        round(
                            SR
                            * row.get(
                                "gap",
                                (
                                    prof["gap"]
                                    if contour != "punch"
                                    else prof["gap"] + 0.07
                                ),
                            )
                        )
                    )
                    ys.append(gap)
                    off += len(gap)
            y = np.concatenate(ys)
            beats.append(
                dict(
                    id=row["id"],
                    start=round(n / SR, 5),
                    speech_end=round((n + len(y)) / SR, 5),
                    text=row["spoken"],
                    delivery=dname,
                    speed=round(speed, 3),
                    pause=pause,
                )
            )
            words.extend(
                dict(
                    text=m["text"],
                    start=round(m["start"] + n / SR, 4),
                    end=round(m["end"] + n / SR, 4),
                )
                for m in ms
            )
            p = np.zeros(round(SR * pause))
            pieces.extend([y, p])
            n += len(y) + len(p)
            report.append(
                f"{i + 1:02d} {row['id']:<12} {dname:<8} speed {speed:.2f} pause {pause:.2f} voice {voice} {len(y) / SR:5.2f}s  {len(row['spoken'].split()) / (len(y) / SR):.1f} w/s"
            )
    audio = np.concatenate(pieces)
    audio *= 0.86 / max(0.001, np.abs(audio).max())
    a.folder.mkdir(parents=True, exist_ok=True)
    with wave.open(str(a.folder / "narration.wav"), "wb") as f:
        f.setparams((1, 2, SR, 0, "NONE", ""))
        f.writeframes((audio * 32767).astype("<i2").tobytes())
    (a.folder / "words.json").write_text(json.dumps(words, indent=2))
    (a.folder / "beats.json").write_text(json.dumps(beats, indent=2))
    sp = [b["speed"] for b in beats]
    pa = [b["pause"] for b in beats]
    warn = []
    if np.std(sp) < 0.03:
        warn.append(
            "WARNING: delivery is monotone (speed std %.3f). Vary delivery per beat."
            % np.std(sp)
        )
    if len(set(pa)) < 3:
        warn.append(
            "WARNING: fewer than 3 distinct pauses. Add pauses before reveals and after hits."
        )
    if beats[-1]["pause"] < 1.2:
        warn.append(
            "NOTE: last beat pause < 1.2 s; the playbook holds the final image about 2 s."
        )
    (a.folder / "VoiceReport.txt").write_text(
        "\n".join(report + [f"total {n / SR:.2f}s, speed std {np.std(sp):.3f}"] + warn)
        + "\n"
    )
    print(f"{n / SR:.2f} s, {len(words)} timed words, speed std {np.std(sp):.3f}")
    [print(w) for w in warn]


if __name__ == "__main__":
    main()
