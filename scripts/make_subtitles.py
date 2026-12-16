"""Write exact SRT cue times and an ASS burn-in layer from the same reviewed strings."""

import sys
from pathlib import Path
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from gzw.edit import cues
from gzw.model import load_project
from gzw.baseline import reviewed_cut


# Typographic line ends only. The source string, punctuation and spacing stay intact.
BREAKS = {
    1: [" ／ "],
    2: [" ／ "],
    4: ["比利时路"],
    5: [" ／ "],
    8: ["／ "],
    9: [" ／ "],
    13: [" ／ "],
    16: ["）"],
    17: [
        " ／ ",
        "同期文献；",
        " ／ ",
        "广州湾地形图、",
        "(1931)、",
        "今湛江地方城建志、",
    ],
}


def wrap(text, limit, index=None):
    if index in BREAKS:
        result = []
        for mark in BREAKS[index]:
            end = text.index(mark) + len(mark)
            result.append(text[:end])
            text = text[end:]
        result.append(text)
        if any(sum("\u4e00" <= c <= "\u9fff" for c in line) > limit for line in result):
            raise ValueError("caption width")
        return result

    lines = []
    while text:
        width = 0
        end = 0
        last = 0
        for i, char in enumerate(text):
            width += 2 if unicodedata.east_asian_width(char) in "FW" else 1
            if width > limit * 2:
                break
            end = i + 1
            if char in " ／，。；、）" and width >= limit:
                last = end
        if end < len(text) and last:
            end = last
        if end < len(text) and text[end] in "，、。；：）》":
            end -= 1
        lines.append(text[:end])
        text = text[end:]
    return lines


def stamp(frame, ass=False):
    h, r = divmod(frame, 86400)
    m, r = divmod(r, 1440)
    s, r = divmod(r, 24)
    if ass:
        return f"{h}:{m:02}:{s:02}.{round(r * 100 / 24):02}"
    return f"{h:02}:{m:02}:{s:02},{round(r * 1000 / 24):03}"


def write(project, out, height=360):
    reviewed_cut(project)
    style = project.subtitles["style"]
    width = height * 16 // 9
    fs = round(height * style["height"] * 1.45)
    margin = round(height * style["bottom"])
    alpha = round(255 * (1 - style["opacity"]))
    out.mkdir(parents=True, exist_ok=True)
    ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Film,{style["font"]},{fs},&H00FFFFFF,&H00FFFFFF,&H{alpha:02X}000000,&H{alpha:02X}000000,0,0,0,0,100,100,0,0,3,2,0,2,12,12,{margin},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    srt = []
    for i, (a, b, text) in enumerate(cues(project), 1):
        lines = wrap(text, style["max_han"], i)
        assert "".join(lines) == text
        srt.append(f"{i}\n{stamp(a)} --> {stamp(b)}\n" + "\n".join(lines))
        ass += (
            f"Dialogue: 0,{stamp(a, True)},{stamp(b, True)},Film,,0,0,0,,"
            + r"\N".join(lines)
            + "\n"
        )
    (out / "gzw_1932.srt").write_text("\n\n".join(srt) + "\n", encoding="utf-8")
    (out / "gzw_1932.ass").write_text(ass, encoding="utf-8")


if __name__ == "__main__":
    write(load_project(), ROOT / "out")
