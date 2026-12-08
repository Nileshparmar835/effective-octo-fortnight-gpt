"""Synthesize a cinema lesson locally before the scene implementation exists."""

import argparse, hashlib, json, os, re, subprocess, sys, wave
from pathlib import Path
import numpy as np
from bunty import assemble
from install_speech import ROOT, MODELS, install

DEFAULTS = {"supertonic3": "M1", "maya2": "Ahana"}


def plan(spec):
    engine = spec["provider"]
    if engine not in DEFAULTS or spec.get("renderer") != "cinema":
        raise ValueError("Choose supertonic3 or maya2 with cinema")
    rows = spec["scenes"]
    notes = spec.get("performance", {})
    actors = spec.get("actors", {})
    keys = {row[0] for row in rows}
    if not rows or len(rows) != len(keys) or (set(notes) | set(actors)) - keys:
        raise ValueError("Check scene IDs, actors and performance keys")
    items = []
    for i, (key, _, caption, speed, _) in enumerate(rows):
        note = notes.get(key, {})
        text = note.get("spoken", caption).strip()
        lang = note.get("language", spec["language"])
        voice = actors.get(key, spec["voice"])
        pause = note.get("pause", 0.85 if i == len(rows) - 1 else 0.16)
        if (
            not re.fullmatch(r"[A-Za-z0-9_-]+", key)
            or not caption.strip()
            or not text
            or note.get("tag")
            or re.search(r"[\[\]<>\r\n]", text + caption)
        ):
            raise ValueError(
                f"Use a safe scene ID and plain spoken text without tags in {key}"
            )
        if lang not in ("hi", "en") or not 0.75 <= speed <= 1.3 or not 0 <= pause <= 3:
            raise ValueError(f"Check language, speed and pause in {key}")
        if lang == "hi" and not re.search(r"[\u0900-\u097f]", text):
            raise ValueError(f"Supply Devanagari in performance.{key}.spoken for Hindi")
        if engine == "supertonic3" and not re.fullmatch("[MF][1-5]", voice):
            raise ValueError("Choose M1–M5 or F1–F5 for Supertonic")
        req = dict(text=text, voice=voice, lang=lang, speed=speed)
        digest = hashlib.sha256(
            json.dumps(
                [engine, MODELS[engine]["revision"], req, 1], sort_keys=True
            ).encode()
        ).hexdigest()[:20]
        items.append(
            dict(
                shot=key,
                caption=caption,
                pause=pause,
                request=req,
                stem=f"{key}-{digest}",
            )
        )
    return items


def load(engine):
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    root = install(engine, check=True)
    if engine == "supertonic3":
        from supertonic import TTS

        tts = TTS(
            model="supertonic-3",
            model_dir=root,
            auto_download=False,
            intra_op_num_threads=3,
            inter_op_num_threads=1,
        )

        def synth(text, voice, lang, speed):
            audio, _ = tts.synthesize(
                text=text,
                voice_style=tts.get_voice_style(voice),
                lang=lang,
                speed=speed,
                total_steps=8,
                verbose=False,
            )
            return audio, tts.sample_rate

    else:
        if sys.platform != "linux":
            raise RuntimeError(
                "Maya requires Linux and an NVIDIA GPU. Choose supertonic3 for CPU."
            )
        import torch

        if (
            not torch.cuda.is_available()
            or torch.cuda.get_device_properties(0).total_memory < 7.5 * 1024**3
        ):
            raise RuntimeError("Maya requires CUDA and an 8 GB or larger GPU")
        os.environ["MAYA3_MIMI_DIR"] = str(root.parent / "mimi")
        os.environ["MAYA3_ECAPA_DIR"] = str(root.parent / "ecapa")
        from maya3 import Maya3TTS

        voices = json.loads((root / "voices/voices.json").read_text(encoding="utf8"))[
            "voices"
        ]
        tts = Maya3TTS.from_pretrained(str(root), max_seats=1)

        def synth(text, voice, lang, speed):
            if not any(
                v["name"] == voice and v["mode"] == "named" and lang in v["langs"]
                for v in voices
            ):
                raise ValueError(f"Unknown Maya voice for {lang}: {voice}")
            audio = tts.generate(text, voice=voice, lang=lang, seed=42)
            if speed != 1:
                data = subprocess.run(
                    [
                        "ffmpeg",
                        "-v",
                        "error",
                        "-f",
                        "f32le",
                        "-ar",
                        "24000",
                        "-ac",
                        "1",
                        "-i",
                        "pipe:0",
                        "-af",
                        f"atempo={speed}",
                        "-f",
                        "f32le",
                        "pipe:1",
                    ],
                    input=np.asarray(audio, dtype="<f4").tobytes(),
                    stdout=subprocess.PIPE,
                    check=True,
                ).stdout
                audio = np.frombuffer(data, dtype="<f4")
            return audio, 24000

    return synth


def prepare(path):
    spec = json.loads(path.read_text(encoding="utf8"))
    items = plan(spec)
    engine = spec["provider"]
    folder = path.parent / "build" / engine
    folder.mkdir(parents=True, exist_ok=True)
    synth = None
    for item in items:
        dest = folder / (item["stem"] + ".wav")
        if dest.exists():
            continue
        if synth is None:
            synth = load(engine)
        audio, sr = synth(**item["request"])
        a = np.asarray(audio).squeeze()
        if (
            a.ndim != 1
            or a.size < sr * 0.1
            or not np.isfinite(a).all()
            or np.max(np.abs(a)) < 1e-4
        ):
            raise ValueError("Invalid speech for " + item["shot"])
        tmp = dest.with_suffix(".part")
        with wave.open(str(tmp), "wb") as f:
            f.setparams((1, 2, sr, 0, "NONE", ""))
            f.writeframes((a * (30000 / np.max(np.abs(a)))).astype("<i2").tobytes())
        tmp.replace(dest)
    assemble(
        path,
        items,
        folder,
        engine,
        engine + " | " + spec["voice"] + " | " + spec["language"],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lesson", type=Path)
    prepare(parser.parse_args().lesson)
