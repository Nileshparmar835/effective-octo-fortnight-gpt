from stage3d import *
from actor import max_rig

teal = "279E99"
white = "FFF8DF"
cold = "65E4FF"
hot = "FF7139"
ink = "172B44"


def soup(s, P, t, steam=True, k=1):
    p = lambda x, y, z: np.array(P) + k * V(x, y, z)
    s.ball(p(0, 0.004, 0), (0.345 * k, 0.09 * k, 0.345 * k), "F6CD70", s=0.42)
    s.cyl(p(0, 0.046, 0), 0.346 * k, 0.09 * k, "FFF4D7")
    s.cyl(p(0, 0.099, 0), 0.32 * k, 0.014 * k, "E34818")
    s.add("ring", p(0, 0.095, 0), 0.337 * k, "FFF2CF")
    for j in range(7):
        a = j * 2.4
        r = 0.07 + 0.027 * j
        s.ball(
            p(r * sin(a), 0.113, r * cos(a)),
            (0.037 * k, 0.009 * k, 0.019 * k),
            "7BAC43" if j % 2 else "FFCE6A",
            rot(0, a),
        )
    if steam:
        for j in range(3):
            for i in range(7):
                a = (t * 0.8 + i * 0.05 + j * 0.26) % 1
                s.ball(
                    p(
                        (j - 1) * 0.134 + 0.035 * sin(8 * a + t * 2),
                        0.126 + 0.41 * a,
                        0,
                    ),
                    (0.015 + 0.012 * sin(a * pi)) * k * (1 - 0.7 * a),
                    "FFEDBC",
                    s=-1.0,
                )


def kitchen(s, t, opening, back=False):
    B = s.box
    B((0, -0.084, 0), (16, 0.16, 15), "CB8C55", hard=True)
    for j in range(-8, 9):
        B((j * 0.64, 0, 0), (0.009, 0.006, 12), "8F634E", hard=True)
    B((0, 2.5, -1.83), (18, 6, 0.16), "FFE0AD", hard=True)
    for i in range(-14, 15):
        for j in range(3):
            B(
                (i * 0.402, 1.37 + 0.28 * j, -1.724),
                (0.391, 0.266, 0.035),
                "F3D7AF" if (i + j) % 3 else "FFEAC3",
                hard=True,
            )
    for i in (-4, -3, -2, -1, 3, 4, 5):
        x = -0.35 + i * 0.85
        B((x, 0.6, -1.05), (0.842, 1.18, 1.29), "2B7979")
        B((x, 0.6, -0.39), (0.79, 1.05, 0.07), "449C92")
        B((x, 1.22, -1.008), (0.861, 0.12, 1.432), "FFE2AA")
        B((x, 0.97, -0.32), (0.31, 0.05, 0.065), "EEAD4C")
        B((x, 2.96, -1.43), (0.84, 1.28, 0.54), "2F8781")
        B((x, 2.53, -1.14), (0.305, 0.051, 0.08), "FFC864")
    for x in [-1.47, -2.68, 2.47]:
        s.cyl((x, 1.45, -0.85), 0.194, 0.33, "EF7544")
        for j in range(8):
            a = j * 2.4
            s.ball(
                (x + 0.16 * cos(a), 1.75 + 0.1 * sin(j), -0.85 + 0.13 * sin(a)),
                (0.083, 0.253, 0.079),
                ["459A65", "7EB951"][j % 2],
                rot(0, -a, 0.64),
            )
    for x in (-0.76, -0.46):
        s.cyl((x, 1.47, -1.05), 0.13, 0.39, "E0A54E")
        s.cyl((x, 1.686, -1.05), 0.141, 0.063, "945436")
    x = 0.87
    B((x, 1.596, -0.764), (1.65, 3.19, 1.425), teal)
    if back:
        B((x, 1.625, -0.007), (1.51, 2.95, 0.09), ink)
        for i in range(10):
            y = 0.54 + i * 0.238
            s.rod((0.29, y, 0.081), (1.46, y, 0.081), 0.043, "C46A42")
            if i < 9:
                a = 0.29 if i % 2 else 1.46
                s.rod((a, y, 0.081), (a, y + 0.238, 0.081), 0.043, "D98653")
        return
    B((x, 1.64, -0.038), (1.44, 2.86, 0.08), "B0DDE4")
    for a in [0.115, 1.625]:
        B((a, 1.61, 0.096), (0.155, 3.08, 0.36), "D4F4EE")
    for y in [0.17, 0.64, 1.29, 1.99, 2.61, 3.09]:
        B((x, y, 0.135), (1.49, 0.062, 0.39), "F3FFFF")
    for j in range(3):
        for i in range(3):
            s.ball(
                (0.452 + i * 0.36, 0.79, 0.146),
                (0.164, 0.145, 0.148),
                ["FDAB2E", "B2D04E", "EB4931"][i],
            )
    for j in range(3):
        a = 0.425 + j * 0.37
        s.cyl((a, 2.202, 0.146), 0.136, 0.348, ["FAAF45", "F5F5DC", "FF7563"][j])
        s.cyl((a, 2.4, 0.146), 0.136, 0.048, ink)
    B((x, 2.94, 0.035), (0.81, 0.06, 0.08), "E5FFFF", s=-1.2)
    A = rot(0, opening * 1.74)

    def door(a, b, c):
        return V(1.67, b, 0.36) + A @ V(a, 0, c)

    B(door(-0.8, 1.61, 0), (1.667, 3.18, 0.205), teal, A, 0.47)
    B(door(-0.8, 1.61, -0.11), (1.48, 2.94, 0.055), "DAF3DA", A)
    B(door(-1.437, 1.78, 0.164), (0.083, 0.85, 0.127), "FFCF76", A)
    for y in [0.67, 1.62, 2.52]:
        B(door(-0.79, y, -0.207), (1.39, 0.128, 0.204), "ACD9D3", A)
    for i in range(3):
        B(
            door(-0.84 + 0.18 * i, 2.63 - 0.14 * i, 0.116),
            (0.23, 0.256, 0.036),
            ["FFBD3C", "FFE7AC", "F35936"][i],
            A @ rot(0, 0, i * 0.3),
        )


def room(s, key, p, t, talk):
    e = ease(p)
    walk = key == "walk"
    place = key == "place"
    back = key in ["wonder", "realize"]
    think = key == "think"
    end = key == "end"
    opening = 1 if walk else 1 - 0.72 * ease((p - 0.72) / 0.28) if place else 0
    kitchen(s, t, opening, back)
    x = -0.615 - 1.12 * (1 - e) if walk else -0.615
    z = 0.86
    P = V(x + 0.51, 1.49, z + 0.26)
    if place:
        P = mix(P, [0.724, 1.414, 0.171], ease(p / 0.56))
    if walk or place:
        soup(s, P, t)
    yaw = 0.87
    look = 0.69
    tilt = 0.03 * sin(t * 3)
    question = 0
    smile = 0
    O = V(x, 0, z)
    hands = [P + V(-0.224, -0.034, 0.18), P + V(0.223, -0.029, -0.12)]
    if walk:
        eye = V(-0.1 + e * 0.5, 1.94, 7.77 - 0.8 * e)
        target = V(x + 0.551, 1.42, 0.52)
    if place:
        O += V(0.418, 0, -0.08) * sin(pi * ease((p - 0.08) / 0.91))
        eye = V(-0.16 + 0.56 * e, 2.79, 6.84 - 0.63 * e)
        target = V(-0.046, 1.63, 0.48)
        hands = [
            mix(h, [-0.55 + i * 0.44, 1.15, 1.26], ease((p - 0.55) / 0.17))
            for i, h in enumerate(hands)
        ]
    if back or end or think:
        yaw = 0.29
        look = 0.48 - 0.61 * ease((p - 0.32) * 2.2)
        smile = float(end or key == "realize")
        question = (1 - smile) * ease(p * 3)
        tilt = 0.145 * sin(e * pi) * (-1 if think else 1)
        hands = [[-0.96, 1.093, 1.04], [-0.16, 1.16, 1.1]]
        if back:
            hands[1] = mix(
                hands[1],
                [0.334, 1.775, 0.207],
                ease(p * 2.8) if key == "wonder" else 1 - e,
            )
            eye = V(0.32 - 0.46 * e, 2.21, 6.83 - 0.32 * e)
            target = V(-0.066, 1.74, 0.33)
        if think:
            hands[1] = mix(hands[1], [-0.408, 1.76, 1.29], ease(p * 4))
            eye = V(-0.376, 2.23, 4.84 - 0.89 * e)
            target = V(-0.59, 2.19 + 0.12 * e, 0.87)
            look = 0.26 + 0.17 * sin(t * 3)
            tilt = -0.116
        if end:
            eye = V(-0.42 + 0.85 * e, 2.03, 6.62 + 1.15 * e)
            target = V(-0.393, 1.635, 0.71)
            hands[1] = mix(
                hands[1], [0.177, 1.531 + 0.05 * sin(t * 4), 1.185], ease(p * 3)
            )
            hands[0] = mix(hands[0], [-1.374, 1.53, 1.08], ease((p - 0.32) * 3))
    max_rig(
        s,
        t,
        O,
        yaw,
        look,
        hands,
        (1 - ease((p - 0.67) * 3)) if walk else 0,
        question,
        smile,
        talk if key in ("think", "realize", "end") else 0,
        tilt,
    )
    return s.shoot(eye, target, 40)


def pipe(s, points, t, col, r=0.086, speed=0.49, fluid="FFF8BC"):
    pts = np.array(points, dtype=float)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    D = np.cumsum(seg)
    s.path(pts, r, col, 0.72)
    for i in range(max(1, int(D[-1] / 0.47))):
        x = (i * 0.47 + t * speed) % D[-1]
        j = int(np.searchsorted(D, x))
        p = mix(pts[j], pts[j + 1], 1 - (D[j] - x) / seg[j])
        s.ball(p + V(0, 0, r * 0.77), 0.48 * r, fluid, s=-1.1)


def coil(s, x, y, t, col, reverse=False, k=1):
    pts = []
    for j in range(6):
        a = [(-0.72), 0.72][:: (-1 if j % 2 else 1)]
        for u in a:
            pts.append([x + u * k, y + (0.8 - j * 0.32) * k, 0])
    pipe(s, pts[::-1] if reverse else pts, t, col, 0.087 * k, 0.94 * k)


def arrow(s, p, d, k, col):
    u = np.array(p)
    v = np.array(d)
    a = V(-v[1], v[0], 0)
    s.rod(u, u + v * k, 0.032 * k, col, -1.12)
    for j in [-1, 1]:
        s.rod(u + v * k, u + v * k * 0.72 + a * 0.23 * k * j, 0.036 * k, col, -1.12)


def flow(s, key, p, t):
    e = ease(p)
    bg = "10293D"
    target = V(0, 0, 0)
    eye = V(1.3 * cos(pi * p), 0.56, 6.82 - 0.5 * e)
    s.box((0, 0, -1.36), (21, 19, 0.09), "183852", hard=True)
    for i in range(-10, 11):
        for a in [0, 1]:
            s.box(
                (i * 0.48 * (1 - a), i * 0.48 * a, -1.302),
                (0.007 + 12 * a, 0.007 + 12 * (1 - a), 0.01),
                "28536B",
                hard=True,
            )
    if key == "air":
        eye = V(1.85 - 3.4 * e, 1.7, 7.04 - 0.42 * e)
        s.box((0, -0.948, 0), (2.51, 0.086, 1.78), "8CD3D8")
        soup(s, [0, -0.707, 0.22], t, False, 2.5)
        for j in range(5):
            a = j * 1.955
            u = (t * 0.56 + j * 0.218) % 1
            arrow(
                s,
                [
                    0.54 * sin(a) + 0.28 * u * sin(a),
                    -0.36 + 1.42 * u,
                    0.28 + 0.42 * cos(a),
                ],
                [0.18 * sin(a), 1, 0],
                0.44,
                hot,
            )
        for j in range(3):
            s.rod(
                (-0.95, 1.04 + j * 0.138, -0.36),
                (0.95, 1.04 + j * 0.138, -0.36),
                0.075,
                cold,
            )
    elif key in ["boil", "release"]:
        boil = key == "boil"
        if p < (0.49 if boil else 0.69):
            f = p / (0.49 if boil else 0.69)
            eye = V(1.55 - 2.65 * f, 0.78 - 0.75 * f, 7.31 - 0.91 * f)
            x = 0.23 if boil else -0.23
            s.box((x, 0, -0.266), (1.63, 2.09, 0.15), "2F5567")
            for i in range(12):
                s.box((x - 0.712 + i * 0.129, 0, -0.134), (0.04, 1.94, 0.098), "76A5AD")
            coil(s, x, 0, t, cold if boil else "F7652B", boil)
            for j in range(5):
                v = (t * 0.79 + j * 0.28) % 1
                arrow(
                    s,
                    [
                        -1.12 + 0.39 * v if boil else 0.49 + 0.24 * v,
                        0.64 - 0.32 * j,
                        0.18,
                    ],
                    [1, 0, 0],
                    0.39,
                    "FF9631",
                )
        else:
            eye = V(0.24 + 0.6 * e, 0.62, 6.12)
            target = V(0, 0, 0.1)
            for j in (-1, 1):
                s.box(
                    (0, 0.495 * j, 0),
                    (4.5, 0.148, 0.49),
                    "84CDDB" if boil else "FF9258",
                )
            for i in range(58):
                f = (t * 0.287 + 0.61803 * i) % 1
                a = f if boil else 1 - f
                j = i % 5
                gas = ease((a - 0.26) * 2.34)
                y = -0.356 + j * 0.113 + gas * (0.143 + 0.112 * sin(i * 27 + t * 4))
                x = (f - 0.5) * 3.77
                s.ball(
                    (x, y, 0.08 + 0.138 * cos(i * 8)),
                    0.047 + 0.018 * (1 - gas),
                    "95EBFF" if boil else "FFD77C",
                    s=0.9,
                )
            for i in range(3):
                u = (t * 0.6 + i * 0.31) % 1
                arrow(
                    s,
                    [
                        i * 0.61 - 0.61,
                        -1.31 + 0.32 * u if boil else 0.65 + 0.32 * u,
                        0.08,
                    ],
                    [0, 1, 0],
                    0.4,
                    hot,
                )
    elif key == "compress":
        rise = (1 - cos(t * 5)) * 0.5
        h = -0.8 + 0.9 * rise
        for a in [-1, 1]:
            s.box((a * 0.611, 0.041, 0), (0.18, 2.01, 0.65), "779CA6")
        s.box((0, 1.018, 0), (1.52, 0.219, 0.8), "3F7386")
        s.box((0, h, 0), (1.07, 0.21, 0.61), "FFC25D")
        s.rod((0, h, 0), (0, -1.48, 0), 0.13, "DCEAF4")
        s.cyl((0, -1.45, 0), 0.401, 0.505, "32789B", rot(pi / 2, 0))
        s.cyl(
            (0.19 * sin(t * 5), -1.45 + 0.19 * cos(t * 5), 0.3),
            0.077,
            0.12,
            "FFD16E",
            rot(pi / 2, 0),
        )
        for i in range(27):
            f = (i + 0.55) / 27
            a = i * 2.39 + t * (2 + rise)
            s.ball(
                (0.429 * sin(a), h + 0.185 + (0.674 - h) * f, 0.206 * cos(a)),
                0.06,
                "FF672A" if rise > 0.6 else "FFB638",
                s=0.66,
            )
        pipe(s, [(0, 1.12, 0), (0, 1.48, 0), (1.28, 1.48, 0)], t, hot)
        eye = V(1.54 - 2.41 * e, 0.621, 8.01 - 0.37 * e)
    elif key == "drop":
        eye = V(0.65 * cos(pi * p), 1.36 - 2.2 * e, 7.96 - 0.59 * sin(pi * p))
        pts = [[-0.91, 1.35, 0], [-0.91, 0.96, 0], [0, 0.96, 0]]
        pipe(s, pts, t, "FFA245", 0.154)
        pts = (
            [[0, 0.96, 0]]
            + [
                [0.43 * sin(j * pi / 8), 0.86 - j * 0.029, 0.43 * cos(j * pi / 8)]
                for j in range(65)
            ]
            + [[0, -1.13, 0]]
        )
        pipe(s, pts, t, "E3934F", 0.044, 1.72)
        pipe(s, [(0, -1.13, 0), (0.915, -1.13, 0), (0.915, -1.55, 0)], t, cold, 0.155)
        for i in range(8):
            q = (t * 0.7 + i * 0.17) % 1
            s.ball(
                (q * 0.91, -1.12 + 0.055 * sin(i + t * 3), 0.146),
                0.032 + 0.025 * q,
                "F3FEFF",
                s=-1.0,
            )
    elif key == "loop":
        eye = V(1.85 - 3.6 * e, 1.55, 7.46)
        coil(s, -0.73, 0, t, cold, True, 0.695)
        coil(s, 0.73, 0, t, hot, False, 0.695)
        pipe(s, [(-1.23, 0.556, 0), (-1.23, 1.14, 0), (0, 1.14, 0)], t, cold)
        pipe(s, [(0, 1.14, 0), (0.23, 1.14, 0), (0.23, 0.556, 0)], t, hot)
        s.cyl((-0.39, 1.14, 0), 0.257, 0.54, "FFBF3E")
        pipe(s, [(0.23, -0.556, 0), (0.23, -1.155, 0), (-0.49, -1.155, 0)], t, "FFB454")
        pipe(
            s,
            [(-0.49, -1.155, 0), (-1.23, -1.155, 0), (-1.23, -0.556, 0)],
            t,
            cold,
            0.048,
        )
        for j in range(3):
            arrow(s, [0.682, 0.38 - j * 0.416, 0.21], [1, 0, 0], 0.68, hot)
    else:
        raise KeyError(key)
    return s.shoot(eye, target, 40, bg)


from PIL import ImageDraw, ImageFilter
from art import font


def title(im, txt, y, sz=63, col="#FFF8D8"):
    d = ImageDraw.Draw(im)
    while font(sz).getlength(txt) > 960:
        sz -= 2
    d.text(
        (540, y),
        txt,
        fill=col,
        font=font(sz),
        anchor="mm",
        stroke_width=6,
        stroke_fill="#0E233B",
    )


def bubble(im, s, t, p):
    if p < 0.19:
        return im
    d = ImageDraw.Draw(im)
    q = ease((p - 0.19) * 3.4)
    grow = ease((p - 0.805) / 0.195)
    for i in range(2):
        r = int((21 + i * 10) * ease((p - 0.19 - 0.065 * i) * 12))
        x = 720 + 59 * i
        y = 535 - 91 * i
        d.ellipse(
            (x - r, y - r, x + r, y + r), fill="#FFFBDE", outline="#183149", width=5
        )
    if q < 0.15:
        return im
    view = flow(s, "air", 0, t)
    r = int(196 * q + 1140 * grow)
    x = int(669 - 129 * grow)
    y = int(243 + 717 * grow)
    mask = Image.new("L", im.size)
    ImageDraw.Draw(mask).ellipse((x - r, y - r, x + r, y + r), fill=255)
    w = int(427 * q + 653 * grow)
    layer = Image.new("RGB", im.size, "#16364A")
    layer.paste(view.resize((w, int(w * 16 / 9))), (x - w // 2, y - int(w * 8 / 9)))
    im.paste(layer, mask=mask)
    d.ellipse((x - r, y - r, x + r, y + r), outline="#FFF9D8", width=13)
    return im


def shot(s, key, p, t, talk):
    if key in ["walk", "place", "think", "wonder", "realize", "end"]:
        im = room(s, key, p, t, talk)
        if key == "think":
            im = bubble(im, s, t, p)
        if key == "walk":
            title(im, "Where does the", 179, 72)
            title(im, "heat go?", 282, 99, "#FFDA56")
        if key == "wonder" and p > 0.32:
            for i in range(3):
                x = 780 + i * 80
                y = 762 - round(ease((p - 0.32) * 3) * 144)
                pts = [(x + 10 * sin(j * 0.45 + t * 7), y - j * 5) for j in range(27)]
                ImageDraw.Draw(im).line(pts, "#FFAA48", 9)
        if key == "realize":
            title(im, "Aha!", 221, 92, "#FFDF68")
        if key == "end" and p > 0.63:
            title(im, "Heat moves out.", 220, 79, "#FFDF68")
        return im
    im = flow(s, key, p, t)
    lab = {
        "air": ("HEAT TRANSFER", "Soup to air"),
        "boil": ("01   EVAPORATOR", "Heat in" if p < 0.49 else "Liquid to gas"),
        "compress": (
            "02   COMPRESSOR",
            "Pressure rises" if p < 0.5 else "Gas gets hotter",
        ),
        "release": ("03   CONDENSER", "Heat out" if p < 0.69 else "Gas to liquid"),
        "drop": (
            "04   CAPILLARY TUBE",
            "Pressure falls" if p < 0.56 else "A colder mixture",
        ),
        "loop": ("THE FULL CYCLE", "Inside to outside"),
    }[key]
    title(im, lab[0], 168, 46, "#80E7F2")
    title(im, lab[1], 263, 76)
    return im
