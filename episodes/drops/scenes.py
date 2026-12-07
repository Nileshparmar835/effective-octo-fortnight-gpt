"""An illustrated condensation experiment. Positions use the same scale across cafe shots."""

from stage3d import *
from actor import max_rig
from art import font
from PIL import ImageDraw
from direction import fall


def drop(s, point, r):
    p = np.array(point)
    s.ball(p, (r, r * 1.22, r * 0.67), s.assets["water"]["color"], s=0.99)
    s.ball(p + V(-0.28, 0.44, 0.53) * r, r * 0.23, "FFFFFF", s=-1)


def can(s, x, wet, t, streak):
    y = 1.44
    z = 0.799
    asset = "chilled" if wet else "room"
    s.cyl((x, y, z), 0.222, 0.69, s.assets[asset]["color"], s=0.68)
    for j in (-1, 1):
        s.cyl((x, y + j * 0.344, z), 0.209, 0.045, "DAE3E6")
        s.add("ring", (x, y + j * 0.369, z), 0.201, "D2DFEA")
    s.add("ring", (x, y + 0.376, z + 0.045), (0.052, 0.06, 0.094), "606A79")
    for a, r, c in [(0, 0.139, "F8E1AB"), (0.008, 0.119, "FF9727")]:
        s.cyl((x, y - 0.025, z + 0.219 + a), r, 0.012, c, rot(pi / 2, 0))
    for j in range(6):
        a = j * pi / 3
        s.rod(
            (x, y - 0.025, z + 0.236),
            (x + 0.112 * sin(a), y - 0.025 + 0.112 * cos(a), z + 0.236),
            0.006,
            "FFF0BD",
        )
    s.ball(
        (x + 0.05, y + 0.125, z + 0.209),
        (0.074, 0.031, 0.018),
        "A0D942",
        rot(0, 0, 0.56),
    )
    if wet:
        for j in range(24):
            a = 1.29 * sin(j * 31.81)
            drop(
                s,
                [x + 0.226 * sin(a), y + 0.302 * cos(j * 17.2), z + 0.226 * cos(a)],
                0.009 + 0.007 * (j % 3),
            )
        if streak:
            s.rod(
                (x + 0.083, y - 0.19, z + 0.214),
                (x + 0.083, y + 0.18, z + 0.214),
                0.009,
                "80EBFF",
            )
        drop(
            s,
            [
                x + 0.083,
                y + (0.211 - 0.038 * sin(2 * t) if not streak else -0.21),
                z + 0.216,
            ],
            0.04,
        )


def cafe(s, key, p, t, talk):
    s.box((0, 1.004, 0.88), (7, 0.178, 1.05), "E7A658")
    s.box((0, 0.479, 0.902), (7, 0.948, 1.02), "97572C")
    for i in range(-10, 11):
        s.box((i * 0.312, 0.56, 1.419), (0.29, 0.82, 0.037), "BE743C")
    s.box((0, 1.99, -2.11), (9, 6, 0.15), "99DFEB")
    for i in range(-8, 9):
        c = "F76C4C" if i % 2 else "FFE6A5"
        s.box((i * 0.49, 3.4, -1.36), (0.49, 0.74, 0.22), c)
        s.ball((i * 0.49, 3.066, -1.36), (0.244, 0.18, 0.111), c)
    for a in (-1, 1):
        s.box((1.451 * a, 1.55, -1.66), (0.108, 3.6, 0.156), "FCE8AD")
        s.box((1.31 * a, 1.259, -1.05), (0.69, 0.48, 0.7), "E98752")
        for i in range(9):
            s.ball(
                (
                    a * (1.31 + 0.304 * sin(i)),
                    1.659 + 0.21 * cos(i),
                    -1 + 0.21 * cos(i * 7),
                ),
                (0.132, 0.446, 0.104),
                ["429672", "97C756"][i % 2],
                rot(0, i, 0.76 * sin(i)),
            )
    s.box((0, 1.261, -1.6), (7, 0.17, 0.57), "FFF1BE")
    for x in (-0.406, 0.406):
        s.ball((x + 0.032, 1.097, 0.807), (0.278, 0.006, 0.247), "94562F")
        can(s, x, x > 0, t, key == "answer")
    head = 0.32 * sin(4 * p) if key == "compare" else 0.12 + 0.08 * sin(t * 2)
    hands = [(-0.729, 1.242, 0.424), (0.757, 1.246 + 0.095 * sin(t * 3), 0.441)]
    if key == "air":
        hands[1] = mix(hands[1], [0.239, 1.753, 0.457], ease(p * 3))
    max_rig(
        s,
        t,
        (0, 0, -0.014),
        0,
        head,
        hands,
        question=float(key != "answer"),
        smile=float(key == "answer"),
        talk=talk if key != "air" else 0,
        tilt=0.093 * sin(t * 2),
    )


def macro(s, key, p, t):
    s.box((0, 0, -1.29), (13, 10, 0.14), "183454")
    if key != "vapor":
        s.box((1.04, 0, 0), (1.36, 5, 0.46), s.assets["chilled"]["color"], s=0.61)
        s.box((0.368, 0, 0.216), (0.06, 5, 0.06), "92E5F7")
    if key != "race":
        for j in range(55):
            u = (j * 0.618 + t * 0.284) % 1
            x = -1.36 + u * (2.76 if key == "vapor" else 1.654)
            y = 1.135 * sin(754.1 * j) + 0.104 * cos(t * 4 + j)
            z = 0.33 + 0.181 * sin(j * 34 + t)
            s.ball(
                (x, y, z), 0.029 + 0.014 * (j % 2), s.assets["vapor"]["color"], s=0.69
            )
    if key in ("bead", "cool"):
        for j in range(8):
            r = 0.03 + (0.077 * ease(1.62 * p - j * 0.071) if key == "bead" else 0)
            drop(s, [0.313, 0.953 - j * 0.264, 0.282], r)
    if key == "race":
        for j in range(-2, 3):
            if j not in (1, 2):
                drop(s, [0.314, j * 0.373, 0.311], 0.056)
        q = ease(p / 0.47)
        if q < 1:
            for a in (-1, 1):
                drop(s, [0.27, 0.569 + a * 0.202 * (1 - q), 0.34], 0.116)
        else:
            y = 0.569 - fall(1.49, max(0, p - 0.61) * 1.74, 7.6)
            drop(s, [0.27, y, 0.34], 0.146)


def shot(s, key, p, t, talk, labels=None):
    if key in ("hook", "compare", "air", "answer"):
        cafe(s, key, p, t, talk)
    else:
        macro(s, key, p, t)
    im = s.shoot(*s.camera)
    d = ImageDraw.Draw(im)

    def text(x, y, txt, size, color="#FFF7DA"):
        if labels:
            txt = labels.get(txt, txt)
            while font(size).getlength(txt) > 950:
                size -= 1
        d.text(
            (x, y),
            txt,
            font=font(size),
            fill=color,
            anchor="mm",
            stroke_width=7,
            stroke_fill="#15243C",
        )

    if key == "hook":
        text(540, 214, "SEALED. STILL WET?", 81, "#FFE56D")
    if key == "compare":
        text(289, 1315, "ROOM TEMP", 46)
        text(800, 1315, "COLD", 48, "#8CEAFF")
    if key == "air":
        text(540, 210, "Look closer…", 72)
        if p > 0.53:
            zoom = ease((p - 0.807) / 0.193)
            r = int(130 * ease((p - 0.53) * 6) + 1100 * zoom)
            cx = int(824 - 284 * zoom)
            cy = int(433 + 527 * zoom)
            for j in range(2):
                x, y = 690 + j * 53, 615 - j * 56
                d.ellipse((x - 16, y - 16, x + 16, y + 16), fill="#FFF9DE")
            macro(s, "vapor", 0, t)
            view = s.shoot([-0.28, 0.22, 5.41], V(0, 0, 0.35), 40)
            mask = Image.new("L", im.size)
            ImageDraw.Draw(mask).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
            im.paste(view, mask=mask)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline="#FFF9DE", width=10)
    if key in ("vapor", "cool", "bead", "race"):
        text(
            540,
            223,
            {
                "vapor": "Water vapor",
                "cool": "Cold metal",
                "bead": "Condensation",
                "race": "Watch them merge",
            }[key],
            77,
            "#FEDE68",
        )
        if key == "vapor":
            text(540, 343, "Magnified view", 47)
    return im
