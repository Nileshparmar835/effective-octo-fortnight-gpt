"""Start a character-driven 3D lesson, preserving every existing episode."""

import argparse, json, re
from pathlib import Path


def create(title, base=Path("episodes"), bunty=False, provider=None, language="en"):
    slug = re.sub("[^a-z0-9]+", "-", title.lower()).strip("-")
    if not slug:
        raise ValueError("Give the episode a title")
    folder = base / slug
    folder.mkdir(parents=True, exist_ok=False)
    rows = [
        [key, heading, "", rate, "primary"]
        for key, heading, rate in [
            ("action", "An ordinary action", 1.06),
            ("puzzle", "An unexpected result", 1.02),
            ("question", title, 0.95),
            ("inside", "Follow the cause", 1.02),
            ("change", "What changes?", 0.99),
            ("return", "Back in the room", 1.01),
        ]
    ]
    spec = dict(
        renderer="cinema",
        production="direction.json",
        title=title,
        voice="am_michael:0.76,am_eric:0.24",
        actors={"question": "am_puck", "return": "am_puck"},
        sources={"primary": "ADD_VERIFIED_URL"},
        scenes=rows,
    )
    if provider:
        from offline_voice import DEFAULTS

        voice = DEFAULTS[provider]
        spec.update(
            provider=provider,
            language=language,
            voice=voice,
            actors={k: voice for k in spec["actors"]},
            performance={},
        )
    if bunty:
        from bunty import BUNTY, PROVIDER

        spec.update(
            provider=PROVIDER,
            voice=BUNTY,
            model_id="eleven_v3",
            actors={key: BUNTY for key in spec["actors"]},
            performance={
                row[0]: {"tag": "curious" if row[0] == "question" else ""}
                for row in rows
            },
        )
    from direction import scaffold

    (folder / "direction.json").write_text(
        json.dumps(scaffold(spec), indent=2), encoding="utf8"
    )
    (folder / "lesson.json").write_text(json.dumps(spec, indent=2), encoding="utf8")
    (folder / "scenes.py").write_text(
        """from stage3d import *
from actor import max_rig

def shot(s,key,p,t,talk):
    # UNFINISHED_SHOT: replace the test object with a topic-specific mechanism.
    if key in ('inside','change'):
        s.box((0,0,0),(1.4,1.4,1.4),'27B4C0',rot(.2,t*.4))
        return s.shoot(*s.camera)
    s.box((0,-.07,0),(9,.14,9),'E6B67E')
    max_rig(s,t,(0,0,0),0,.18*sin(t),[(-.52,1.1,.16),(.54,1.21+.35*ease(p),.31)],
            question=float(key=='question'),smile=float(key=='return'),
            talk=talk if key in ('question','return') else 0)
    return s.shoot(*s.camera,bg='FEDDAA')
""",
        encoding="utf8",
    )
    print(folder / "lesson.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--bunty", action="store_true")
    group.add_argument("--provider", choices=["supertonic3", "maya2"])
    parser.add_argument("--language", choices=["hi", "en"])
    parser.add_argument("title", nargs="+")
    args = parser.parse_args()
    if args.language and not args.provider:
        parser.error("--language requires --provider")
    create(
        " ".join(args.title),
        bunty=args.bunty,
        provider=args.provider,
        language=args.language or "en",
    )
