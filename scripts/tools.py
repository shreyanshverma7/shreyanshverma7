"""Draws "Tools I reach for": tool logos in dots, grouped by domain.

    python scripts/tools.py          (needs pillow)

Every logo is cut to its true outline, so it stays sharp when small. Inside,
it starts solid and comes apart into dots towards the bottom right. The
outlines are in logos/shapes.json; see logos/package.json to add one.
The names also live in the README as alt text: keep the two in step.
"""
import json
import math
import pathlib
import re

from PIL import Image, ImageChops, ImageDraw

from activity import AMBER, THEMES, text

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHAPES = json.loads((ROOT / "scripts/logos/shapes.json").read_text())

GROUPS = [
    ("Languages", [("python", "Python"), ("sql", "SQL"), ("javascript", "JavaScript"),
                   ("cplusplus", "C++"), ("c", "C")]),
    ("AI and ML", [("langgraph", "LangGraph"), ("pytorch", "PyTorch"), ("tensorflow", "TensorFlow"),
                   ("scikitlearn", "scikit-learn"), ("opencv", "OpenCV")]),
    ("Data", [("pandas", "Pandas"), ("numpy", "NumPy"), ("postgresql", "PostgreSQL"), ("mysql", "MySQL")]),
    ("Apps", [("react", "React"), ("fastapi", "FastAPI"), ("streamlit", "Streamlit")]),
    ("Cloud", [("aws", "AWS"), ("docker", "Docker"), ("kubernetes", "Kubernetes"),
               ("terraform", "Terraform"), ("git", "Git")]),
    ("Design", [("figma", "Figma"), ("illustrator", "Illustrator")]),
]
# Smallest dot, as a share of the grid. Finer artwork stays closer to solid.
SMALLEST = {"aws": .58, "mysql": .58, "react": .56, "pandas": .54, "postgresql": .52, "pytorch": .5,
            "kubernetes": .5, "javascript": .5, "numpy": .5, "opencv": .46, "git": .46, "docker": .44}
TALL, AREA, PITCH = 54, 46, 3.7  # longest side, square root of the area, dot spacing
WIDE, EDGE, SLOT = 400, 33, (400 - 2 * 33) / 4  # a group, its first logo's centre, logo spacing


def mask(outline):
    """The shape as a small bitmap, to skip dots that would not show."""
    m = Image.new("1", (550, 550))
    for part in outline.split("M")[1:]:
        n = [int(v) / 2 + 275 for v in re.findall(r"-?\d+", part)]
        layer = Image.new("1", m.size)
        ImageDraw.Draw(layer).polygon(list(zip(n[::2], n[1::2])), fill=1)
        m = ImageChops.logical_xor(m, layer)
    return m


def logo(id, cx, cy, c):
    s = SHAPES[id]
    k = min(TALL / max(s["w"], s["h"]), AREA / math.sqrt(s["w"] * s["h"])) / 1000
    pitch, big = PITCH / k, max(s["w"], s["h"]) * 1000
    n, clips, art = int(520 / pitch) + 2, "", ""
    for part, fill in (("ink", c["ink"]), ("soft", c["ink"]), ("amber", AMBER)):
        if part not in s:
            continue
        shape, sizes = mask(s[part]), {}
        for j in range(-n, n + 1):
            for i in range(-n, n + 1):
                x, y = i * pitch, j * pitch
                fade = min(1, max(0, (x + y) / big / .95 + .5))
                if (id, part) == ("cplusplus", "amber"):
                    r = .75  # the pluses are smaller than a dot
                elif part == "soft":
                    r = .3 - .04 * fade
                else:
                    r = .75 - (.75 - SMALLEST.get(id, .41)) * fade
                r = round(r * 25) / 25
                px, py, reach = x / 2 + 275, y / 2 + 275, r * pitch / 2 + 1
                if shape.crop([int(px - reach), int(py - reach), int(px + reach) + 1, int(py + reach) + 1]).getbbox():
                    sizes.setdefault(r, []).append(f"M{i} {j}h0")
        clips += f'<clipPath id="{id}-{part}"><path d="{s[part]}" clip-rule="evenodd"/></clipPath>'
        dots = "".join(f'<path stroke-width="{2 * r:.2f}" d="{"".join(d)}"/>' for r, d in sorted(sizes.items()))
        art += f'<g clip-path="url(#{id}-{part})"><g transform="scale({pitch:.2f})" stroke="{fill}">{dots}</g></g>'
    return f'<g transform="translate({cx:.1f} {cy:.1f}) scale({k:.5f})" stroke-linecap="round">{clips}{art}</g>'


def panel(theme, mobile):
    c = THEMES[theme]
    w = 400 if mobile else 846
    step = 152 if mobile else 150
    # group, row, left edge, width, first logo's centre
    if mobile:  # apps and design share the last row
        places = [(g, row, 0, WIDE, EDGE) for row, g in enumerate((0, 1, 2, 4))]
        places += [(3, 4, 0, 3 * SLOT - 14, EDGE), (5, 4, 3 * SLOT + 8, WIDE - 3 * SLOT - 8, 3 * SLOT + EDGE)]
    else:
        places = [(g, g // 2, x := g % 2 * (w - WIDE), WIDE, x + EDGE) for g in range(6)]
    body = ""
    for g, row, x, wide, first in places:
        name, tools = GROUPS[g]
        y = row * step
        art, end = text(name, x, y + 17, 20, "serif", c["ink"])
        n = int((x + wide - 13.5 - end) / 6) * 6
        body += art + (f'<path d="M{x + wide - 1.5 - n:.1f} {y + 11.5}h{n}" stroke="{c["faint"]}" stroke-width="2.2" '
                       'stroke-dasharray="0 6" stroke-linecap="round"/>')
        for i, (id, label) in enumerate(tools):
            cx = first + SLOT * i
            half = text(label, 0, 0, 13, "sans", "")[1] / 2
            body += logo(id, cx, y + 63, c) + text(label, cx - half, y + 111, 13, "sans", c["muted"])[0]
    h = step * (4 if mobile else 2) + 118
    alt = "Tools. " + " ".join(f"{g}: {', '.join(n for _, n in t)}." for g, t in GROUPS)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" fill="none" '
            f'role="img" aria-label="{alt}">{body}</svg>')


if __name__ == "__main__":
    for theme in THEMES:
        for mobile in (False, True):
            f = ROOT / "assets" / f"tools-{theme}{'-sm' if mobile else ''}.svg"
            f.write_text(panel(theme, mobile))
            print(f.name, f.stat().st_size // 1024, "KB")
