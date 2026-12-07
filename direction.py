"""Shared production contract, cinematography, contact helpers and timed script."""

import json, math, re
from pathlib import Path
import numpy as np
from stage3d import V, ease, mix


def read(path, spec):
    if not spec.get("production"):
        return None
    if spec["production"] != "direction.json":
        raise ValueError("Use sibling direction.json")
    d = json.loads(path.with_name("direction.json").read_text(encoding="utf8"))
    rows = spec["scenes"]
    if list(d["shots"]) != [row[0] for row in rows]:
        raise ValueError("Shot keys/order differ from script")
    for field in ("audience", "question", "answer", "payoff", "cover"):
        if not d.get(field, "").strip():
            raise ValueError("Missing " + field)
    if len(set(d["hooks"])) < 3 or d["hooks"][0] != rows[0][2]:
        raise ValueError("Put selected opening first and supply two alternatives")
    for name, a in d["assets"].items():
        if not a["description"].strip() or not re.fullmatch(
            "[A-Fa-f0-9]{6}", a["color"]
        ):
            raise ValueError("Invalid asset " + name)
    state = {}
    voices = {}
    used = set()
    for key, _, line, _, _ in rows:
        shot = d["shots"][key]
        room = d["sets"][shot["set"]]
        for preset in (room, shot):
            if "light" in preset:
                vector(preset["light"], True)
        if (
            not room["description"].strip()
            or not shot["action"].strip()
            or not shot["sound"].strip()
        ):
            raise ValueError("Incomplete direction " + key)
        if not 300 <= shot["caption_y"] <= 1650:
            raise ValueError("Caption outside safe area " + key)
        if not 15 <= shot["fov"] <= 75:
            raise ValueError("Check lens " + key)
        for view in ("from", "to"):
            eye, aim = shot[view]
            vector(eye)
            vector(aim)
        for q in np.linspace(0, 1, 11):
            camera(shot, q)
        who = shot["speaker"]
        voice = spec.get("actors", {}).get(key, spec["voice"])
        if voices.setdefault(who, voice) != voice:
            raise ValueError("Voice changed for " + who)
        if who != "Narrator" and who not in shot["visible"]:
            raise ValueError("Missing speaker " + key)
        for asset in shot["visible"]:
            if asset not in d["assets"]:
                raise ValueError("Unknown asset " + asset)
            used.add(asset)
        for asset, pair in shot["states"].items():
            if asset not in shot["visible"] or len(pair) != 2 or not all(pair):
                raise ValueError("Invalid prop state " + key)
            before, after = pair
            if state.get(asset, before) != before:
                raise ValueError(f"{key}: discontinuity for {asset}")
            state[asset] = after
        for name in shot["visible"]:
            if d["assets"][name].get("tracked") and name not in shot["states"]:
                raise ValueError("Missing state for " + name)
        if not shot["cue"] or shot["cue"].casefold() not in line.casefold():
            raise ValueError("Cue absent in " + key)
    if used != set(d["assets"]):
        raise ValueError("Unused assets " + str(set(d["assets"]) - used))
    return d


def vector(v, nonzero=False):
    if (
        len(v) != 3
        or not all(math.isfinite(x) for x in v)
        or (nonzero and np.linalg.norm(v) < 1e-6)
    ):
        raise ValueError("Invalid direction vector")


def camera(row, p):
    eye, aim = mix(row["from"], row["to"], ease(p))
    if np.linalg.norm((eye - aim)[[0, 2]]) < 1e-4:
        raise ValueError("Degenerate camera")
    return eye, aim, row["fov"]


def fall(distance, seconds, g=9.81):
    """Displacement toward a support surface in meters."""
    if distance < 0 or g <= 0:
        raise ValueError("Check gravity or clearance")
    return min(distance, 0.5 * g * max(0, seconds) ** 2)


def timed_script(out, spec, d, beats, ends, words):
    lines = [
        "# " + spec["title"],
        d["question"],
        "**Answer**  " + d["answer"],
        "**Cover**  " + d["cover"],
        "## Opening options",
    ] + [f"{i}. {h}" for i, h in enumerate(d["hooks"], 1)]
    notes = []
    for i, (row, b, end) in enumerate(zip(spec["scenes"], beats, ends, strict=True), 1):
        key, heading, line, rate, ref = row
        shot = d["shots"][key]
        start = b["start"]
        cue = next(
            (
                w["start"]
                for w in words
                if start <= w["start"] < b["speech_end"]
                and shot["cue"].casefold() in w["text"].casefold()
            ),
            None,
        )
        if cue is None:
            notes.append("Check cue timing for " + key)
        duration = b["speech_end"] - start
        if len(line.split()) / duration > 3.8:
            notes.append("Listen for rushed speech in " + key)
        lines.extend(
            [
                f"## {i}. {heading} · {start:.2f}–{end:.2f} s",
                f"**{shot['speaker']}**  {line}",
                shot["action"],
                f"Set {shot['set']} · {shot['fov']}° · {shot['sound']}",
                (
                    f"Target word **{shot['cue']}** at {cue:.2f} s"
                    if cue is not None
                    else "Check timing manually."
                ),
                f"[Evidence]({spec['sources'][ref]})",
            ]
        )
    lines += ["## Ending", d["payoff"], "## Review notes", *notes]
    (out / "script.md").write_text("\n\n".join(lines) + "\n", encoding="utf8")


def scaffold(spec):
    """Editable shot plan, intentionally incomplete until written for the subject."""
    d = dict(
        audience="",
        question=spec["title"],
        answer="",
        payoff="",
        cover="",
        hooks=["", "", ""],
        sets={
            "room": dict(description="", light=[-0.55, 0.86, 0.58]),
            "inside": dict(description="", light=[0.6, 0.6, 0.4]),
        },
        assets={
            "Max": dict(
                description="Returning learner in the orange hoodie", color="EF5423"
            ),
            "object": dict(description="", color="249C92", tracked=True),
        },
        shots={},
    )
    for key, *_ in spec["scenes"]:
        inside = key in ("inside", "change")
        target = 0 if inside else 1.44
        d["shots"][key] = dict(
            speaker="Max" if key in spec.get("actors", {}) else "Narrator",
            set="inside" if inside else "room",
            visible=["object"] if inside else ["Max", "object"],
            states={"object": ["", ""]},
            cue="",
            action="",
            sound="",
            caption_y=1530,
            fov=40,
            **{
                "from": [[0.4, 1.92, 6], [0, target, 0]],
                "to": [[-0.2, 1.86, 5.66], [0, target, 0]],
            },
        )
    return d
