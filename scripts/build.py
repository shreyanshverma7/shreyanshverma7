"""Builds the README artwork in assets/ from the content below.

    pip install fonttools brotli uharfbuzz pillow
    python scripts/build.py path/to/portfolio/frontend/public/fonts

Text is drawn as outlines, because GitHub serves README images without web
fonts. The words also live in the README as alt text: keep the two in step.
"""
import io
import json
import math
import pathlib
import sys

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

from activity import AMBER, THEMES

FONTS = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

NAME = ("Shreyansh", "Verma")
LINE = "I turn ideas into working products."

# id, title, description, status, can a visitor try it today?
PROJECTS = [
    ("agent", "Data Analysis Agent",
     "Ask questions of a CSV, Excel or JSON file in plain language. A team of agents works out the answer.",
     "Live demo", True),
    ("leadscout", "LeadScout",
     "Finds local businesses that are busy but invisible online, and drafts the pitch for each one.",
     "Waitlist open", True),
    ("praxisjee", "PraxisJEE",
     "Past JEE questions you can see, with interactive solutions instead of a wall of algebra.",
     "Pre-launch", False),
    ("cardpilot", "Cardpilot",
     "Which credit card to use for a purchase in India, from rules that cite their source.",
     "Prototype", False),
]

# Leads the list, drawn larger.
FEATURE = ("Tally Lab",
           "A motion-graphics studio run by one person, AI and automation. "
           "Nothing goes out until a human has approved every step.",
           "Reels on Instagram")

TOOLS = [
    ("Languages", "Python, SQL, JavaScript, C++, C"),
    ("AI and ML", "LangGraph, PyTorch, TensorFlow, scikit-learn, OpenCV"),
    ("Data", "Pandas, NumPy, PostgreSQL, MySQL"),
    ("Apps", "React, FastAPI, Streamlit"),
    ("Cloud", "AWS, Docker, Kubernetes, Terraform, Git"),
    ("Design", "Figma, Illustrator"),
]

# 11 x 19 frames, the shape of a reel: script, storyboard, finished piece.
FRAMES = ["""
###########
#.........#
#.........#
#.######..#
#.........#
#.####....#
#.........#
#.........#
#.#######.#
#.........#
#.#####...#
#.........#
#.######..#
#.........#
#.........#
#.####....#
#.........#
#.........#
###########""", """
###########
#.........#
#.#######.#
#.#.....#.#
#.#oo...#.#
#.#######.#
#.........#
#.#######.#
#.#..o..#.#
#.#.ooo.#.#
#.#######.#
#.........#
#.#######.#
#.#...oo#.#
#.#..ooo#.#
#.#######.#
#.........#
#.........#
###########""", """
ooooooooooo
o.........o
o.........o
o.........o
o..o......o
o..oo.....o
o..oooo...o
o..ooooo..o
o..oooooo.o
o..ooooo..o
o..oooo...o
o..oo.....o
o..o......o
o.........o
o.........o
o.........o
o.oooo....o
o.........o
ooooooooooo"""]

# 11 x 11 pictures. '#' ink dot, 'o' amber dot, '.' empty.
GLYPHS = {
    # bars, with the answer picked out
    "agent": """
...........
........o..
........o..
.....#..o..
.....#..o..
.....#..o..
..#..#..o..
..#..#..o..
..#..#..o..
..#..#..o..
...........""",
    # map pin
    "leadscout": """
...#####...
..#######..
.###ooo###.
.##ooooo##.
.##ooooo##.
.###ooo###.
..#######..
...#####...
....###....
.....#.....
...........""",
    # projectile over a surface
    "praxisjee": """
...........
....###....
...#...#...
..#.....#..
..#.....#..
.#.......#.
.#.......#.
#........oo
#........oo
...........
###########""",
    # payment card
    "cardpilot": """
...........
...........
###########
#.........#
###########
###########
#.........#
#.oo......#
#.........#
###########
...........""",
}


class Face:
    def __init__(self, filename):
        font = TTFont(FONTS / filename)
        font.flavor = None
        buf = io.BytesIO()
        font.save(buf)
        self.data = buf.getvalue()
        self.tt = TTFont(io.BytesIO(self.data))
        self.glyphs = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        self.upem = self.tt["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(self.data))

    def _shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf)
        return list(zip(buf.glyph_infos, buf.glyph_positions))

    def width(self, text, size, track=0.0):
        run = self._shape(text)
        return (sum(p.x_advance for _, p in run) / self.upem + track * len(run)) * size

    def path(self, text, x, y, size, track=0.0):
        s = size / self.upem
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for info, pos in self._shape(text):
            t = (s, 0, 0, -s, x + pos.x_offset * s, y - pos.y_offset * s)
            self.glyphs[self.order[info.codepoint]].draw(TransformPen(pen, t))
            x += pos.x_advance * s + track * size
        return pen.getCommands()

    def wrap(self, text, size, width):
        lines = [""]
        for word in text.split():
            trial = f"{lines[-1]} {word}".strip()
            if self.width(trial, size) <= width:
                lines[-1] = trial
            else:
                lines.append(word)
        return lines


SERIF = Face("gambetta-600.woff2")
SANS = Face("satoshi-400.woff2")
SANS_M = Face("satoshi-500.woff2")


def svg(w, h, body, label, style=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{label}"><title>{label}</title>'
        + (f"<style>{style}</style>" if style else "") + body + "</svg>\n"
    )


def monogram(cols, rows, text="SV"):
    """How much of each grid cell the letters cover, 0 to 1."""
    k = 24
    font = ImageFont.truetype(io.BytesIO(SERIF.data), 1000)
    l, t, r, b = font.getbbox(text)
    img = Image.new("L", (r - l, b - t))
    ImageDraw.Draw(img).text((-l, -t), text, font=font, fill=255)
    img = img.resize((cols * k, rows * k))
    cells = img.resize((cols, rows), Image.BOX)
    return [[cells.getpixel((c, r)) / 255 for c in range(cols)] for r in range(rows)]


# Plays once: the letters swell out of the grid, as on shreyanshverma.xyz.
HERO_CSS = (
    ".d{transform-box:fill-box;transform-origin:center;"
    "animation:g .7s cubic-bezier(.22,1,.36,1) var(--t) both}"
    "@keyframes g{from{transform:scale(.18);opacity:.25}}"
    "@media(prefers-reduced-motion:reduce){.d{animation:none}}"
)


def hero(theme, mobile):
    c = THEMES[theme]
    if mobile:
        w, h, pitch = 400, 456, 10
        mx, my, cols, rows = 14, 14, 38, 25
        size, tx, base, lead, sub = 72, 0, 336, 66, 22
    else:
        w, h, pitch = 846, 330, 10
        mx, my, cols, rows = 448, 42, 38, 25
        size, tx, base, lead, sub = 88, 0, 136, 84, 23
    out = []
    # The resting grid, fading out before it reaches the name.
    grid = []
    for r in range(int(h / pitch) if not mobile else rows + 4):
        for q in range(int(w / pitch)):
            x = mx % pitch + q * pitch
            y = my % pitch + r * pitch
            fade = 1 if mobile else min(1, max(0, (x - 400) / 90))
            if mobile:
                fade = min(1, max(0, (my + (rows + 1) * pitch - y) / 40))
            if fade > 0.05 and x < w - 2:
                grid.append((x, y, round(fade, 1)))
    for level in sorted({g[2] for g in grid}):
        d = "".join(f"M{x} {y}h0" for x, y, f in grid if f == level)
        out.append(f'<path d="{d}" stroke="{c["faint"]}" stroke-opacity="{level}" '
                   'stroke-width="1.8" stroke-linecap="round"/>')
    cells = monogram(cols, rows)
    for r, row in enumerate(cells):
        for q, cover in enumerate(row):
            if cover < 0.14:
                continue
            radius = pitch * 0.47 * math.sqrt(cover)
            delay = 0.15 + (q + r * 0.6) * 0.02
            out.append(f'<circle class="d" style="--t:{delay:.2f}s" cx="{mx + q * pitch}" '
                       f'cy="{my + r * pitch}" r="{radius:.1f}" fill="{AMBER}"/>')
    out.append(f'<path fill="{c["ink"]}" d="{SERIF.path(NAME[0], tx, base, size, -0.02)}'
               f'{SERIF.path(NAME[1], tx, base + lead, size, -0.02)}"/>')
    out.append(f'<path fill="{c["muted"]}" d="{SANS.path(LINE, tx + 2, base + lead + (54 if not mobile else 46), sub)}"/>')
    return svg(w, h, "".join(out), f"{' '.join(NAME)}. {LINE}", HERO_CSS)


def glyph(picture, x, y, pitch, c):
    ink = amber = rest = ""
    for r, row in enumerate(picture.strip().split("\n")):
        assert len(row) == 11, (picture, r)
        for q, ch in enumerate(row):
            p = f"M{x + (q + .5) * pitch:g} {y + (r + .5) * pitch:g}h0"
            if ch == "#":
                ink += p
            elif ch == "o":
                amber += p
            else:
                rest += p
    dot = 'stroke-linecap="round"'
    return (f'<path d="{rest}" stroke="{c["faint"]}" stroke-width="{pitch * .26:.1f}" {dot}/>'
            f'<path d="{ink}" stroke="{c["ink"]}" stroke-width="{pitch * .76:.1f}" {dot}/>'
            f'<path d="{amber}" stroke="{AMBER}" stroke-width="{pitch * .84:.1f}" {dot}/>')


def status(text, live, x, y, size, c):
    """Filled dot: open it today. Ring: not yet."""
    mark = (f'<circle cx="{x + 5}" cy="{y - size * .34:.1f}" r="5" fill="{AMBER}"/>' if live else
            f'<circle cx="{x + 5}" cy="{y - size * .34:.1f}" r="4" fill="none" stroke="{c["muted"]}" stroke-width="2"/>')
    return mark + f'<path fill="{c["ink"]}" d="{SANS_M.path(text, x + 18, y, size)}"/>'


def project(p, theme, mobile):
    pid, title, desc, state, live = p
    c = THEMES[theme]
    if mobile:
        w, pitch, left, dsize = 400, 6, 88, 17
        lines = SANS.wrap(desc, dsize, w - left)
        h = 66 + len(lines) * 24 + 44
        body = glyph(GLYPHS[pid], 0, 24, pitch, c)
        body += f'<path fill="{c["ink"]}" d="{SERIF.path(title, left, 44, 27, -0.01)}"/>'
        y = 74
        for i, line in enumerate(lines):
            body += f'<path fill="{c["muted"]}" d="{SANS.path(line, left, y + i * 24, dsize)}"/>'
        body += status(state, live, left, y + len(lines) * 24 + 8, 16, c)
    else:
        w, h, pitch, left, dsize = 846, 136, 8, 124, 17
        lines = SANS.wrap(desc, dsize, 500)
        assert len(lines) <= 2, (pid, lines)
        body = glyph(GLYPHS[pid], 0, 24, pitch, c)
        body += f'<path fill="{c["ink"]}" d="{SERIF.path(title, left, 53, 30, -0.01)}"/>'
        for i, line in enumerate(lines):
            body += f'<path fill="{c["muted"]}" d="{SANS.path(line, left, 82 + i * 25, dsize)}"/>'
        body += status(state, live, 706, 52, 17, c)
    body += f'<path d="M0 .5H{w}" stroke="{c["rule"]}"/>'
    return svg(w, h, body, f"{title}. {desc} {state}.")


def feature(theme, mobile):
    c = THEMES[theme]
    title, desc, state = FEATURE
    if mobile:
        w, h, pitch, gap, x0, y0 = 400, 452, 11, 18.5, 0, 12
        ty, size, dsize, width = 284, 44, 19, 390
    else:
        w, h, pitch, gap, x0, y0 = 846, 236, 9.6, 16, 497, 20
        ty, size, dsize, width = 74, 52, 20, 420
    body = "".join(glyph(f, x0 + i * (11 * pitch + gap), y0, pitch, c) for i, f in enumerate(FRAMES))
    body += f'<path fill="{c["ink"]}" d="{SERIF.path(title, 0, ty, size, -0.02)}"/>'
    lines = SANS.wrap(desc, dsize, width)
    for i, line in enumerate(lines):
        body += f'<path fill="{c["muted"]}" d="{SANS.path(line, 1, ty + 38 + i * 28, dsize)}"/>'
    body += status(state, True, 1, ty + 38 + len(lines) * 28 + 12, 17, c)
    return svg(w, h, body, f"{title}. {desc} {state}.")


def tools(theme, mobile):
    """Names set like the project titles, on the same left edge."""
    c = THEMES[theme]
    w, left, size, step = (400, 0, 23, 32) if mobile else (846, 124, 25, 36)
    y, body = 0, ""
    for i, (group, names) in enumerate(TOOLS):
        if i:
            body += f'<path d="M0 {y}.5H{w}" stroke="{c["rule"]}"/>'
        y += 38
        body += f'<path fill="{c["muted"]}" d="{SANS.path(group, 0, y, 17)}"/>'
        if mobile:
            y += 32
        x = left
        for name in names.split(", "):
            wide = SERIF.width(name, size, -0.01)
            if x + wide > w:
                x, y = left, y + step
            body += f'<path fill="{c["ink"]}" d="{SERIF.path(name, x, y, size, -0.01)}"/>'
            x += wide + 26
        y += 24
    return svg(w, y, body, "Tools. " + " ".join(f"{g}: {n}." for g, n in TOOLS))


def footer(theme, mobile):
    """The grid from the top of the page, settling into a wave."""
    c = THEMES[theme]
    w, h, pitch = (400, 90, 10) if mobile else (846, 110, 10)
    rest, dots = "", ""
    for q in range(int(w / pitch)):
        for r in range(int(h / pitch)):
            x, y = 6 + q * pitch, 5 + r * pitch
            t = x / w
            crest = h * (.52 - .2 * math.sin(t * 2.2 * math.pi + .6) - .1 * math.sin(t * 5.1 * math.pi))
            depth = (y - crest) / (h * .5)
            if depth <= 0:
                rest += f"M{x} {y}h0"
            else:
                dots += f'<circle cx="{x}" cy="{y}" r="{pitch * (.12 + .35 * min(1, depth)):.1f}"/>'
    return svg(w, h, f'<path d="{rest}" stroke="{c["faint"]}" stroke-width="1.8" stroke-linecap="round"/>'
                     f'<g fill="{AMBER}">{dots}</g>', "")


def lettering():
    """Just the outlines activity.py needs to redraw its panel each day."""
    chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789, "
    out = {}
    for key, face in (("serif", SERIF), ("sans", SANS)):
        out[key] = {"upem": face.upem, "glyphs": {}}
        for ch in chars:
            name = face.tt.getBestCmap()[ord(ch)]
            pen = SVGPathPen(face.glyphs, ntos=lambda v: str(round(v)))
            face.glyphs[name].draw(pen)
            out[key]["glyphs"][ch] = [face.glyphs[name].width, pen.getCommands()]
    return json.dumps(out, separators=(",", ":"))


for theme in THEMES:
    for mobile in (False, True):
        tail = f"{theme}{'-sm' if mobile else ''}.svg"
        (OUT / f"hero-{tail}").write_text(hero(theme, mobile))
        (OUT / f"tally-{tail}").write_text(feature(theme, mobile))
        (OUT / f"tools-{tail}").write_text(tools(theme, mobile))
        (OUT / f"footer-{tail}").write_text(footer(theme, mobile))
        for p in PROJECTS:
            (OUT / f"{p[0]}-{tail}").write_text(project(p, theme, mobile))
(pathlib.Path(__file__).parent / "lettering.json").write_text(lettering())
print(len(list(OUT.glob("*.svg"))), "files,", sum(f.stat().st_size for f in OUT.glob("*.svg")) // 1024, "KB")
