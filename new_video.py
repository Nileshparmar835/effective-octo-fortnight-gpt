"""Make an editable episode. Existing directories are protected."""

import json, re, sys
from pathlib import Path


def create(title, base=Path("episodes")):
    slug = re.sub("[^a-z0-9]+", "-", title.lower()).strip("-")
    if not slug:
        raise ValueError("Provide a title")
    folder = base / slug
    folder.mkdir(parents=True, exist_ok=False)
    lesson = {
        "title": title,
        "voice": "am_michael",
        "sources": {"primary": "ADD_VERIFIED_URL"},
        "pronounce": {},
        "scenes": [
            ["question", title, "", 1.01, "primary"],
            ["flow", "Follow the change", "", 0.98, "primary"],
            ["answer", "What changed?", "", 1.02, "primary"],
        ],
    }
    (folder / "lesson.json").write_text(json.dumps(lesson, indent=2), encoding="utf8")
    (folder / "scenes.py").write_text(
        """from art import *
# Replace these labels and add the physical mechanism before delivery.
def draw(s,key,p):
    if key=="question":
        s.bot(540,970,1.7)
        s.label(780,655,"?",150,orange)
    elif key=="flow":
        s.line([(540,600),(540,1200)],ink,12)
        for i,name in enumerate(["Input","Process","Result"]):
            s.box(540,600+i*300,600,155,mint if p>=i*.42 else pale,40,8)
            s.label(540,600+i*300,name,58)
        s.dot(540,600+600*ease(p),22,orange)
    elif key=="answer":
        s.bot(540,800,1.35)
        s.label(540,1160,"Replace with the answer",60)
    else: raise KeyError(key)
""",
        encoding="utf8",
    )
    print(folder / "lesson.json")


if __name__ == "__main__":
    create(" ".join(sys.argv[1:]))
