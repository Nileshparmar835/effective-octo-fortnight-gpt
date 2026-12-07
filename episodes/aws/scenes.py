from art import *


def draw(s, key, p):
    t = s.t
    bob = 18 * sin(t * 2)
    z = ease(p * 5)
    x = 540
    if key in ("ask", "cloud"):
        if key == "ask":
            s.cloud(x, 695 + bob, 1.48, "AWS")
            s.bot(x, 1150, 1.52)
            s.label(840, 980 + bob, "?", 132, orange)
        else:
            for j in range(3):
                y = 1130 - j * 284 + 130 * (1 - ease(p * 4 - j * 0.8))
                s.cloud(
                    x + (-1) ** j * 80,
                    y + bob,
                    1.04 - j * 0.09,
                    "AWS" if j == 0 else "?",
                )
            s.bot(871, 1260, 0.71)
    elif key in ("rack", "rows"):
        k = 1.22 - 0.45 * ease(p * 1.8) if key == "rows" else 1.14 + 0.055 * p
        for a in [-2, -1, 1, 2, 0]:
            s.rack(510 + a * 395 * k, 900, k, a == 0)
        s.bot(795, 1195, 0.86)
        if key == "rack":
            s.box(380, 902, 310, 87, yellow, 20, 7)
            s.label(380, 900, "SERVER", 46)
    elif key == "tap":
        s.phone(490, 885, 1.12, False)
        q = ease((p - 0.12) * 4) - ease((p - 0.56) * 4)
        x = 821 - 250 * q
        y = 1330 - 176 * q
        s.line([(x + 119, y + 107), (x, y)], ink, 90)
        s.line([(x + 119, y + 107), (x, y)], "#F7AA76", 73)
        s.dot(x, y, 46, "#F7AA76", 8)
        if 0.36 < p < 0.59:
            r = 50 + 390 * (p - 0.36)
            s.d.ellipse((x - r, y - r, x + r, y + r), outline=orange, width=8)
    elif key in ("send", "returning"):
        back = key == "returning"
        q = ease(p * 1.65)
        s.line([(284, 1090), (284, 746), (792, 746)], ink, 13)
        s.phone(
            284,
            1090,
            0.65 + (0.23 * ease((p - 0.62) * 3) if back else 0),
            back and q > 0.95,
        )
        s.rack(792, 746, 0.78, True)
        a = (1 - q if back else q) * 852
        x = 284 + max(0, a - 344)
        y = 1090 - min(a, 344)
        if q < 0.98:
            s.box(x, y, 165, 82, yellow, 20, 7)
            s.label(x, y, "MENU" if back else "GET", 35)
        if back and q > 0.95:
            s.bot(765, 1200, 0.9)
    elif key in ("virtual", "chip", "allocate"):
        h = 775 + 130 * (1 - z) if key == "virtual" else 676
        s.box(540, h + 15, 720, 316, ink, 48)
        s.box(540, h, 720, 316, white, 48, 9)
        s.pizza(346, h, 103)
        s.label(687, h - 47, "Pizza site", 53)
        s.box(687, h + 51, 307, 76, mint, 15)
        s.label(687, h + 50, "EC2 instance", 34)
        if key == "virtual":
            s.bot(540, 1190, 1.05)
        else:
            q = ease(p * 2.1) if key == "chip" else 1
            for x in (353, 727):
                s.line([(x, 835), (x, 1090)], ink, 10)
                s.dot(x, 846 + (t % 1) * 207, 17, orange)
            y = 1155 + 185 * (1 - q)
            s.box(540, y, 836, 282, ink, 40)
            for i, name in enumerate(["CPU", "Memory"]):
                x = 350 + i * 380
                for a in range(7):
                    s.box(x + (a - 3) * 36, y, 15, 216, pale, 4)
                s.box(x, y, 300, 182, blue if i else mint, 20, 9)
                s.label(x, y - 18, name, 50, white if i else ink)
                for j in range(6):
                    s.box(
                        x + (j - 2.5) * 36,
                        y + 47,
                        25,
                        22,
                        yellow if j < 3 + 2 * sin(t * 4 + i) else ink,
                        3,
                    )
    elif key == "facility":
        s.poly([(88, 690), (540, 468), (992, 690)], ink)
        s.box(540, 983, 904, 602, white, 8, 10)
        for i in range(3):
            s.rack(275 + i * 246, 961, 0.62, True)
        for j in range(3):
            s.line(
                [
                    (153 + a, 1208 + j * 18 + 12 * sin(a * 0.025 - t * 5 + j))
                    for a in range(776)
                ],
                blue,
                7,
            )
        s.poly(
            [(543, 494), (461, 610), (531, 610), (509, 671), (617, 554), (549, 554)],
            yellow,
        )
        s.box(540, 1350, 612, 86, white, 35)
        s.label(540, 1350, "Power  +  Cooling", 53)
    elif key == "recap":
        s.rack(345, 874, 0.97, True)
        s.phone(749, 880, 0.75, True)
        s.label(345, 1274, "AWS", 49)
        s.label(749, 1274, "Pizza shop", 45)
        s.bot(542, 556, 0.73)
    else:
        raise KeyError(key)
