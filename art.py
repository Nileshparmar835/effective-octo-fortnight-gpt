from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
from pathlib import Path
from math import sin, cos, pi

ink = "#142942"
mint = "#3CE2BA"
orange = "#FF693F"
yellow = "#FFCB53"
white = "#FFFEF5"
blue = "#5284FF"
pale = "#BFDDEF"


@lru_cache(150)
def font(n):
    return ImageFont.truetype(
        str(Path(__file__).parent / "assets/OpenSans-ExtraBold.ttf"), n
    )


def ease(v):
    v = min(1, max(0, v))
    return v * v * (3 - 2 * v)


class Stage:
    def __init__(self, t, bg):
        self.im = Image.new("RGB", (1080, 1920), bg)
        self.d = ImageDraw.Draw(self.im)
        self.t = t

    def box(self, x, y, w, h, c, r=25, b=0):
        self.d.rounded_rectangle(
            (x - w / 2, y - h / 2, x + w / 2, y + h / 2), r, c, ink, b
        )

    def dot(self, x, y, r, c, b=0):
        self.d.ellipse((x - r, y - r, x + r, y + r), c, ink, b)

    def label(self, x, y, s, n, c=ink, width=940):
        while font(n).getlength(s) > width and n > 24:
            n -= 2
        if font(n).getlength(s) > width:
            raise ValueError("Shorten label " + s)
        self.d.text((x, y), s, font=font(n), fill=c, anchor="mm")

    def line(self, pts, c, w):
        self.d.line(pts, c, w, joint="curve")

    def poly(self, p, c):
        self.d.polygon(p, c)

    def cloud(self, x, y, k, word):
        for col, r in [(ink, 10), (white, 0)]:
            for a, b, z in [
                (-137, 0, 86),
                (-48, -55, 109),
                (68, -36, 91),
                (143, 10, 78),
            ]:
                self.dot(x + a * k, y + b * k, z * k + r, col)
            self.box(x, y + 36 * k, 316 * k + r * 2, 102 * k + r * 2, col, 30)
        self.label(x, y - 4, word, int(70 * k), ink, int(330 * k))

    def bot(self, x, y, k):
        t = self.t
        y += 15 * sin(t * 3)
        for a in [-1, 1]:
            h = y + (32 + 42 * sin(t * 4 + a)) * k
            self.line(
                [(x + a * 88 * k, y + 58 * k), (x + a * 145 * k, h)], ink, int(k * 21)
            )
            self.dot(x + a * 145 * k, h, 24 * k, yellow, 6)
        self.box(x, y + 87 * k, 142 * k, 95 * k, orange, 35, 8)
        self.dot(x, y + 103 * k, 13 * k, white)
        self.line([(x, y), (x + 20 * k, y - 119 * k)], ink, 10)
        self.dot(x + 20 * k, y - 119 * k, 18 * k, orange, 6)
        self.box(x, y, 235 * k, 155 * k, yellow, 60, 9)
        self.box(x, y, 193 * k, 107 * k, ink, 45)
        for a in [-1, 1]:
            self.box(
                x + (a * 41 + 6 * sin(t * 2)) * k,
                y - 6 * k,
                19 * k,
                (5 if t % 3 < 0.12 else 39) * k,
                mint,
                10,
            )
        self.d.arc((x - 18 * k, y + 4 * k, x + 18 * k, y + 30 * k), 0, 180, white, 5)

    def rack(self, x, y, k, focus=False):
        w = 310 * k
        h = 665 * k
        self.poly(
            [
                (x + w / 2 - 9, y - h / 2),
                (x + w * 0.72, y - h * 0.425),
                (x + w * 0.72, y + h * 0.45),
                (x + w / 2 - 9, y + h / 2),
            ],
            "#406382",
        )
        self.box(x, y, w, h, ink, round(24 * k))
        for j in range(9):
            cy = y + (j - 4) * 70 * k
            self.box(
                x,
                cy,
                270 * k,
                57 * k,
                yellow if j == 4 and focus else "#48678B",
                int(9 * k),
            )
            for a in range(7):
                self.box(x + (a * 18 - 111) * k, cy, 9 * k, 33 * k, ink, 2)
            for a in range(3):
                self.dot(
                    x + (a * 23 + 58) * k,
                    cy,
                    7 * k,
                    mint if sin(self.t * 6 + j * 17 + a) > -0.4 else ink,
                )

    def pizza(self, x, y, r):
        self.dot(x, y, r, "#E78934", 7)
        self.dot(x, y, r * 0.85, yellow)
        for i in range(6):
            a = i * pi / 3 + self.t * 0.18
            self.line(
                [(x, y), (x + r * 0.94 * cos(a), y + r * 0.94 * sin(a))], "#BE6129", 4
            )
            self.dot(
                x + r * 0.57 * cos(a + 0.5),
                y + r * 0.57 * sin(a + 0.5),
                r * 0.14,
                "#E74935",
            )
            self.dot(
                x + r * 0.32 * cos(a + 0.32),
                y + r * 0.32 * sin(a + 0.32),
                r * 0.052,
                "#268858",
            )

    def phone(self, x, y, k, show):
        self.box(x + 15, y + 18, k * 434, k * 759, "#729CB1", int(64 * k))
        self.box(x, y, k * 434, k * 759, white, int(64 * k), int(22 * k))
        self.box(x, y - 329 * k, 119 * k, 23 * k, ink, 15)
        self.label(x, y - 225 * k, "PIZZA CLUB", int(48 * k))
        self.pizza(x, y - 17 * k, 151 * k)
        self.box(x, y + 232 * k, 330 * k, 103 * k, mint if show else orange, 30, 5)
        self.label(x, y + 230 * k, "$12" if show else "MENU", int(47 * k))
