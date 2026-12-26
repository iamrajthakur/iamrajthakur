"""Draw assets/banner.svg: a 16x2 character LCD module, pixel by pixel.

Edit TOP and PAGES (16 characters at most each), then run:
    python3 scripts/build_banner.py
"""
from pathlib import Path

TOP = "RAJ PRATAP SINGH"
PAGES = ["EMBEDDED SYSTEMS", "C, ARDUINO, 8051", "B.TECH ECE  2027"]
SECONDS_PER_PAGE = 4

# 5x7 glyphs, one row per number, most significant bit on the left.
FONT = {
    " ": (0, 0, 0, 0, 0, 0, 0),
    "A": (14, 17, 17, 31, 17, 17, 17), "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (14, 17, 16, 16, 16, 17, 14), "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31), "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (14, 17, 16, 23, 17, 17, 15), "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (14, 4, 4, 4, 4, 4, 14), "J": (7, 2, 2, 2, 2, 18, 12),
    "K": (17, 18, 20, 24, 20, 18, 17), "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17), "N": (17, 17, 25, 21, 19, 17, 17),
    "O": (14, 17, 17, 17, 17, 17, 14), "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13), "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30), "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14), "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 21, 10), "X": (17, 17, 10, 4, 10, 17, 17),
    "Y": (17, 17, 17, 10, 4, 4, 4), "Z": (31, 1, 2, 4, 8, 16, 31),
    "0": (14, 17, 19, 21, 25, 17, 14), "1": (4, 12, 4, 4, 4, 4, 14),
    "2": (14, 17, 1, 2, 4, 8, 31), "3": (31, 2, 4, 2, 1, 17, 14),
    "4": (2, 6, 10, 18, 31, 2, 2), "5": (31, 16, 30, 1, 1, 17, 14),
    "6": (6, 8, 16, 30, 17, 17, 14), "7": (31, 1, 2, 4, 8, 8, 8),
    "8": (14, 17, 17, 14, 17, 17, 14), "9": (14, 17, 17, 15, 1, 2, 12),
    ".": (0, 0, 0, 0, 0, 12, 12), ",": (0, 0, 0, 0, 12, 4, 8),
    "-": (0, 0, 0, 31, 0, 0, 0), "/": (0, 1, 2, 4, 8, 16, 0),
    "+": (0, 4, 4, 31, 4, 4, 0), "&": (12, 18, 20, 8, 21, 18, 13),
}

PINS = "VSS VDD VO RS RW E D0 D1 D2 D3 D4 D5 D6 D7 A K".split()
PITCH, DOT = 10, 9          # pixel spacing and pixel size
CELL = 60                   # one character cell: 5 pixels plus a gap
LEFT, ROW_1, ROW_2 = 125, 122, 212


def pixels(text, top):
    """SVG path covering every lit pixel of one line."""
    if len(text) > 16:
        raise SystemExit(f"{text!r} is longer than 16 characters")
    return "".join(
        f"M{LEFT + col * CELL + x * PITCH} {top + y * PITCH}h{DOT}v{DOT}h-{DOT}z"
        for col, char in enumerate(text)
        for y, bits in enumerate(FONT[char])
        for x in range(5)
        if bits >> (4 - x) & 1
    )


def cells(top):
    return "".join(
        f'<rect x="{LEFT + c * CELL}" y="{top}" width="50" height="70" fill="url(#off)"/>'
        for c in range(16)
    )


def build():
    total = SECONDS_PER_PAGE * len(PAGES)
    share = 100 / len(PAGES)
    pages = "".join(
        f'<path class="page" style="animation-delay:{i * SECONDS_PER_PAGE - (total if i else 0)}s" d="{pixels(p, ROW_2)}"/>'
        for i, p in enumerate(PAGES)
    )
    header = "".join(
        f'<circle cx="{135 + i * 62}" cy="28" r="9" fill="#d8b25a"/>'
        f'<circle cx="{135 + i * 62}" cy="28" r="4" fill="#0b2a1c"/>'
        f'<text x="{135 + i * 62}" y="55">{name}</text>'
        for i, name in enumerate(PINS)
    )
    holes = "".join(
        f'<circle cx="{x}" cy="{y}" r="15" fill="#d8b25a"/><circle cx="{x}" cy="{y}" r="9" fill="#0b2a1c"/>'
        for x in (36, 1164) for y in (36, 334)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 370" role="img" aria-labelledby="t">
<title id="t">A 16x2 character LCD reading: {TOP}, {", ".join(PAGES)}</title>
<defs><pattern id="off" x="{LEFT}" y="{ROW_1}" width="{PITCH}" height="{PITCH}" patternUnits="userSpaceOnUse"><rect width="{DOT}" height="{DOT}" fill="#1d2b05" opacity=".07"/></pattern></defs>
<style>
text{{font:600 14px ui-monospace,Menlo,Consolas,monospace;fill:#cfe5d6;text-anchor:middle}}
.page{{opacity:0;animation:page {total}s step-end infinite}}
.page:first-of-type{{opacity:1}}
@keyframes page{{0%{{opacity:1}}{share:.3f}%{{opacity:0}}100%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.page{{animation:none}}}}
</style>
<rect width="1200" height="370" rx="14" fill="#12553a"/>
{holes}{header}
<rect x="70" y="72" width="1060" height="272" rx="8" fill="#15181a"/>
<rect x="98" y="98" width="1004" height="208" rx="4" fill="#b4cf3a"/>
{cells(ROW_1)}{cells(ROW_2)}
<path fill="#1d2b05" d="{pixels(TOP, ROW_1)}"/>
<g fill="#1d2b05">{pages}</g>
</svg>
"""


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets" / "banner.svg"
    out.write_text(build())
