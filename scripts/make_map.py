"""Original engraved-style schematic. All map labels are outside the 3D scenes."""

import argparse
import sys
from functools import lru_cache
from math import cos, sin, tau
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gzw.seeds import rng_for

PAPER = "#ebdfc0"
INK = "#302f27"
RED = "#98432c"
ROUTE = [
    (395, 129),
    (402, 158),
    (431, 196),
    (428, 218),
    (458, 246),
    (499, 263),
    (523, 299),
    (547, 304),
    (576, 338),
    (612, 350),
]
COAST = [
    (565, -10),
    (589, 47),
    (532, 90),
    (458, 98),
    (433, 119),
    (459, 147),
    (492, 153),
    (473, 169),
    (494, 203),
    (546, 216),
    (560, 250),
    (608, 276),
    (632, 319),
    (630, 358),
    (644, 379),
    (600, 383),
    (582, 431),
    (534, 470),
    (530, 550),
]


@lru_cache(None)
def font(size, serif=True):
    face = "Serif" if serif else "Sans"
    return ImageFont.truetype(
        f"/usr/share/fonts/opentype/noto/Noto{face}CJK-Regular.ttc", size, index=2
    )


def polyline(d, points, color, width=1):
    d.line(points, fill=color, width=width, joint="curve")


@lru_cache(None)
def plate():
    im = Image.new("RGB", (960, 540), PAPER)
    d = ImageDraw.Draw(im)
    rng = rng_for("S00/engraving", 1932)
    for x in range(16, 954, 51):
        d.line((x, 0, x, 540), fill="#d6cbae")
    for y in range(16, 530, 51):
        d.line((0, y, 960, y), fill="#d6cbae")
    for x, y in [(76, 95), (286, 263), (190, 406), (495, 66), (385, 431), (65, 314)]:
        for i in range(5):
            pts = []
            for j in range(65):
                angle = tau * j / 64
                r = 39 + 7 * i + 4 * sin(angle * 3) + 6 * cos(angle * 5)
                pts.append(
                    (
                        x + r * cos(angle),
                        y + 0.41 * r * sin(angle) + 0.28 * r * cos(angle),
                    )
                )
            polyline(d, pts, "#c8b994")
    d.polygon(COAST + [(961, 550), (961, -10)], fill="#b1c5c0")
    for i in (15, 9, 5, 2, 0):
        polyline(
            d, [(x + i, y) for x, y in COAST], "#749396" if i else INK, 1 if i else 2
        )
    for _ in range(460):
        x, y = rng.randint(644, 958), rng.randrange(540)
        d.line((x, y, x + rng.randint(3, 19), y), fill="#9fb7b4")
    for x, y in (ROUTE[0], ROUTE[-1]):
        for _ in range(35):
            a = x + rng.randrange(-28, 13)
            b = y + rng.randrange(-12, 18)
            d.rectangle((a, b, a + rng.randint(3, 6), b + 2), fill="#796d54")
    polyline(d, ROUTE, INK, 7)
    polyline(d, ROUTE, PAPER, 5)
    polyline(d, ROUTE, RED, 3)
    for x, y in (ROUTE[0], ROUTE[-1]):
        d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=RED, outline=PAPER, width=2)

    def label(x, y, text, size, color=INK, anchor="lm"):
        d.text(
            (x, y),
            text,
            font=font(size),
            anchor=anchor,
            fill=color,
            stroke_width=2,
            stroke_fill=PAPER,
        )

    label(366, 104, "赤坎", 25, anchor="rm")
    label(366, 131, "Tché-Kam", 19, anchor="rm")
    label(562, 355, "西营", 25, anchor="rm")
    label(562, 381, "Fort-Bayard", 19, anchor="rm")
    label(378, 223, "西赤路", 22, RED, "rm")
    label(378, 248, "12 km", 17, RED, "rm")
    d.text((765, 229), "广  州  湾", font=font(25), anchor="mm", fill="#455e60")
    d.text((765, 262), "Kouang-Tchéou-Wan", font=font(17), anchor="mm", fill="#455e60")
    for i in range(8):
        a = i * tau / 8
        x, y = 850, 109
        r = 34 if not i % 2 else 20
        d.polygon(
            [
                (x - 4 * sin(a), y + 4 * cos(a)),
                (x + r * cos(a), y + r * sin(a)),
                (x + 4 * sin(a), y - 4 * cos(a)),
            ],
            fill=INK if i % 2 == 0 else "#657c79",
        )
    d.text((850, 60), "N", font=font(15), anchor="mm", fill=INK)
    return im


def frame(t):
    # Keep the disclaimer and border fixed during the optical push.
    u = t * t * (3 - 2 * t)
    im = plate().resize(
        (960, 540),
        Image.Resampling.BICUBIC,
        box=(80 * u, 28 * u, 960 - 32 * u, 540 - 35 * u),
    )
    d = ImageDraw.Draw(im)
    for edge, w in [(13, 2), (18, 1)]:
        d.rectangle((edge, edge, 959 - edge, 539 - edge), outline=INK, width=w)
    d.rectangle((39, 43, 204, 179), fill=PAPER, outline=INK, width=2)
    d.rectangle((44, 48, 199, 174), outline=INK)
    d.text((121, 82), "广 州 湾", fill=INK, font=font(28), anchor="mm")
    d.line((67, 108, 175, 108), fill=RED, width=2)
    d.text((121, 135), "1 9 3 2", fill=RED, font=font(26), anchor="mm")
    d.text(
        (928, 509), "示意图，非原图翻拍", fill=INK, font=font(15, False), anchor="rs"
    )
    return im


def inset(t):
    im = Image.new("RGB", (260, 137), PAPER)
    d = ImageDraw.Draw(im)
    d.rectangle((3, 3, 256, 133), outline=INK, width=2)
    d.polygon(
        [(165, 4), (123, 34), (202, 76), (194, 133), (255, 133), (255, 4)],
        fill="#9fb8b3",
    )
    route = [
        (int(176 - (612 - x) * 0.55), int(105 - (350 - y) * 0.35))
        for x, y in ROUTE[::-1]
    ]
    polyline(d, route, INK, 3)
    v = t * (len(route) - 1)
    j = min(int(v), len(route) - 2)
    x, y = [a + (b - a) * (v - j) for a, b in zip(route[j], route[j + 1])]
    polyline(d, route[: j + 1] + [(x, y)], RED, 4)
    d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=RED, outline="white", width=2)
    for pos, text in [((14, 13), "赤坎"), ((196, 89), "西营"), ((15, 96), "示意图")]:
        d.text(pos, text, font=font(18), fill=INK)
    return im


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--inset", action="store_true")
    args = parser.parse_args()
    (ROOT / "out").mkdir(exist_ok=True)
    (inset(0.5) if args.inset else frame(0)).save(
        ROOT / "out" / ("route.png" if args.inset else "opening.png")
    )
