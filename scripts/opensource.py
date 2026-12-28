"""Draws the open source panel: one thread per project, one bead per pull request.

    python3 scripts/opensource.py prs.json

prs.json is a list of {repo, pr, state, merged_at, opened}. Filled beads are
merged, rings are in review; closed, unmerged ones are left out. The panel keeps
its size as the list grows: beads stack before they shrink, and the projects with
the fewest pull requests share the last thread, shown as counts. Display names
live in opensource.json.
"""
import html
import json
import math
import pathlib
import re
import sys

from activity import AMBER, THEMES, text

ROOT = pathlib.Path(__file__).resolve().parent.parent
OWNER = "shreyanshverma7"
THREADS = 6


def plural(n, word):
    return f"{n:,} {word}" + ("" if n == 1 else "s")


def load(path):
    names = json.loads((ROOT / "scripts/opensource.json").read_text())
    projects = {}
    for p in sorted(json.loads(pathlib.Path(path).read_text()), key=lambda p: p["opened"]):
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", p["repo"]):
            sys.exit(f"Not a repository name: {p['repo']!r}")
        if p["repo"].split("/")[0].lower() == OWNER or not (p["merged_at"] or p["state"] == "open"):
            continue
        name = names.get(p["repo"]) or p["repo"].split("/")[1]
        projects.setdefault(name, []).append(bool(p["merged_at"]))
    if not projects:
        sys.exit("No pull requests in the list; panel left alone.")
    return projects


def lanes(projects):
    """Most pull requests first; merged beads lead each thread."""
    ranked = sorted(projects.items(), key=lambda kv: (-len(kv[1]), -sum(kv[1])))
    if len(ranked) > THREADS:
        rest = ranked[THREADS - 1:]
        ranked = ranked[:THREADS - 1] + [(f"{len(rest)} more projects", [m for _, v in rest for m in v])]
    return [(name, sorted(v, reverse=True)) for name, v in ranked]


def panel(projects, theme, mobile):
    c = THEMES[theme]
    rows = lanes(projects)
    every = [m for v in projects.values() for m in v]
    merged, review = sum(every), len(every) - sum(every)
    if mobile:
        w, top, step, sx, x1, x2, nx, size = 400, 196, 50, 14, 66, 196, 214, 21
        big, by = 92, 84
    else:
        w, top, step, sx, x1, x2, nx, size = 846, 34, 48, 262, 420, 600, 626, 26
        big, by = 128, 0
    ys = [top + i * step for i in range(len(rows))]
    h = max(ys[-1] + 34, 0 if mobile else 230)
    if not mobile:
        off = (h - (ys[-1] - ys[0])) / 2 - ys[0]
        ys = [y + off for y in ys]
        by = h / 2 + 18
    body = ""

    # The count, and the key to the beads.
    art, end = text(f"{len(every):,}", 0, by, big, "serif", c["ink"])
    body += art
    if mobile:
        lx, ly = end + 20, by - 34
        body += text("pull requests to", lx, ly, 19, "sans", c["muted"])[0]
        body += text(plural(len(projects), "project"), lx, ly + 26, 19, "sans", c["muted"])[0]
        kx, ky, gap = 1, by + 46, 0
    else:
        body += text(f"pull requests to {plural(len(projects), 'project')}", 2, by + 34, 18, "sans", c["muted"])[0]
        kx, ky = 2, by + 72
    x = kx
    for on, n, word in ((True, merged, "merged"), (False, review, "in review")):
        body += bead(x + 7, ky - 6, 7, on, c)
        art, x = text(f"{n:,} {word}", x + 22, ky, 17, "sans", c["ink"])
        body += art
        x += 24

    # Threads leave one point and settle on a level each.
    if mobile:
        sy = ky + 22
        curve = lambda y, stop: f"M{sx} {sy}V{y - 22}Q{sx} {y} {sx + 22} {y}H{stop:.1f}"
    else:
        sy = h / 2
        curve = lambda y, stop: f"M{sx} {sy:g}C{sx + 86} {sy:g} {x1 - 92} {y:g} {x1 - 12} {y:g}H{stop:.1f}"
    # One size of bead for every project. Busy ones stack, so beads stay easy to tell apart.
    folded = len(projects) > THREADS
    most = max(len(v) for _, v in (rows[:-1] if folded else rows))
    room = lambda deep: min(26, (step - 8) / deep if deep > 1 else 26, (x2 - x1) / max(1, math.ceil(most / deep) - 1))
    deep = max((1, 2, 3), key=lambda d: (round(room(d), 1), -d))
    pitch = room(deep)
    r = min(9.5, pitch * .4)
    stacks = []
    for name, beads in rows:
        tall = deep if len(beads) > 3 else 1
        odd = len(beads) % tall
        stacks.append([beads[:odd]] * bool(odd) + [beads[i:i + tall] for i in range(odd, len(beads), tall)])
    for i, y in enumerate(ys):
        if folded and i == len(ys) - 1:
            stop = x2 - 124
        elif len(stacks[i][-1]) == 1:
            stop = x2 - 10
        else:  # a stack: end at its near side, not between its beads
            stop = x2 - 10 - (len(stacks[i]) - 1) * pitch - (0 if len(stacks[i][0]) == 1 else r + 5)
        body += (f'<path d="{curve(y, stop)}" fill="none" stroke="{c["thread"]}" stroke-width="2.4" '
                 'stroke-linecap="round" stroke-dasharray="0 7"/>')
    if not mobile:
        body += f'<circle cx="{sx}" cy="{sy:g}" r="5" fill="{c["ink"]}"/>'
    for row, ((name, beads), y) in enumerate(zip(rows, ys)):
        if folded and row == len(rows) - 1:  # the rest, counted as in the key
            x = x2 - 3
            for on, n in ((False, len(beads) - sum(beads)), (True, sum(beads))):
                if n:
                    wide = text(f"{n:,}", 0, 0, 17, "sans", "")[1]
                    x -= wide
                    body += text(f"{n:,}", x, y + 6, 17, "sans", c["ink"])[0] + bead(x - 15, y, 7, on, c)
                    x -= 40
        else:
            for i, column in enumerate(stacks[row]):
                for j, on in enumerate(column):
                    body += bead(x2 - 10 - (len(stacks[row]) - 1 - i) * pitch, y + (j - (len(column) - 1) / 2) * pitch, r, on, c)
        s = size
        while text(name, 0, 0, s, "serif", "")[1] > w - nx:
            s -= 1
        body += text(name, nx, y + s * .33, s, "serif", c["ink"])[0]
    label = (f"Open source. {plural(len(every), 'pull request')} to {plural(len(projects), 'project')}: "
             f"{merged} merged, {review} in review. "
             + ", ".join(f"{n} {len(v)}" for n, v in rows) + ".")
    label = html.escape(label)
    h = round(h)
    return label, (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
                   f'role="img" aria-label="{label}"><title>{label}</title>{body}</svg>\n')


def bead(x, y, r, merged, c):
    if merged:
        return f'<circle cx="{x:.1f}" cy="{y:g}" r="{r:.1f}" fill="{AMBER}"/>'
    s = max(1.4, r * .27)
    return (f'<circle cx="{x:.1f}" cy="{y:g}" r="{r - s / 2:.1f}" fill="{c["page"]}" '
            f'stroke="{c["ink"]}" stroke-width="{s:.1f}"/>')


for theme, page, thread in (("light", "#ffffff", "#b9b9c0"), ("dark", "#0d1117", "#4b4f58")):
    THEMES[theme].update(page=page, thread=thread)


def main():
    projects = load(sys.argv[1])
    out = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "assets"
    for theme in THEMES:
        for mobile in (False, True):
            label, art = panel(projects, theme, mobile)
            (out / f"opensource-{theme}{'-sm' if mobile else ''}.svg").write_text(art)
    # Images cannot be read aloud, so the numbers go in the alt text too.
    if len(sys.argv) == 2:
        readme = ROOT / "README.md"
        old = readme.read_text()
        new, n = re.subn(r'alt="Open source\.[^"]*"', lambda _: f'alt="{label}"', old)
        if n != 1:
            sys.exit("The open source panel is missing from README.md.")
        readme.write_text(new)
    print(html.unescape(label))


if __name__ == "__main__":
    main()
