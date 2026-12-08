"""Copy the sealed-can example for an offline voice without changing the original."""

import argparse, json, shutil
from pathlib import Path
from offline_voice import DEFAULTS
from install_speech import ROOT


def example(provider, language, base=ROOT / "episodes"):
    source = ROOT / "episodes" / ("bunty-can" if language == "hi" else "drops")
    target = base / f"can-{provider}-{language}"
    spec = json.loads((source / "lesson.json").read_text(encoding="utf8"))
    voice = DEFAULTS[provider]
    spec.update(
        provider=provider,
        language=language,
        voice=voice,
        actors={k: voice for k in spec["actors"]},
    )
    spec.pop("model_id", None)
    for note in spec.get("performance", {}).values():
        note.pop("tag", None)
        for word, reading in [
            ("can", "कैन"),
            ("same", "सेम"),
            ("soda", "सोडा"),
            ("water vapor", "वॉटर वेपर"),
            ("condensation", "कंडेन्सेशन"),
            ("leak", "लीक"),
        ]:
            note["spoken"] = note["spoken"].replace(word, reading)
    target.mkdir(parents=True, exist_ok=False)
    for name in ("scenes.py", "direction.json"):
        shutil.copyfile(source / name, target / name)
    path = target / "lesson.json"
    path.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf8")
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("provider", choices=DEFAULTS)
    parser.add_argument("language", choices=["en", "hi"])
    args = parser.parse_args()
    print(example(args.provider, args.language))
