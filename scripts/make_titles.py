"""The entire approved credit cue is burned separately, below the title."""

import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_map import PAPER, ROOT, font


def end_card():
    im = Image.new("RGB", (960, 540), "#282c29")
    d = ImageDraw.Draw(im)
    for x in [22, 28]:
        d.rectangle((x, x, 959 - x, 539 - x), outline="#9d9175")
    d.text(
        (480, 77),
        "K O U A N G - T C H É O U - W A N",
        fill="#c4ae8d",
        font=font(16),
        anchor="mm",
    )
    d.text((480, 151), "广州湾  ·  1932", font=font(56), fill=PAPER, anchor="mm")
    for a, b in [(300, 464), (496, 660)]:
        d.line((a, 215, b, 215), fill="#9d9175")
    d.polygon([(480, 209), (486, 215), (480, 221), (474, 215)], fill="#d0b686")
    d.text(
        (480, 251),
        "西 营     ·     西 赤 路     ·     赤 坎",
        fill=PAPER,
        font=font(19),
        anchor="mm",
    )
    return im


if __name__ == "__main__":
    (ROOT / "out").mkdir(exist_ok=True)
    end_card().save(ROOT / "out/end.png")
