"""Draws the activity panel: a year of contributions, streaks and profile visits.

The daily workflow runs this with only the standard library. Lettering comes
from lettering.json, which build.py exports from the site's fonts.

    GITHUB_TOKEN=... python scripts/activity.py
    python scripts/activity.py --cached    # redraw from activity.json
"""
import datetime as dt
import json
import math
import os
import pathlib
import re
import sys
import urllib.request

LOGIN = "shreyanshverma7"
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "scripts" / "activity.json"

AMBER = "#ff6b00"
THEMES = {
    "light": dict(ink="#0f0f11", muted="#5b5b64", faint="#d9d9de", rule="#e4e4e7"),
    "dark": dict(ink="#fafafa", muted="#a1a1aa", faint="#33363d", rule="#2a2d33"),
}


def get(url, body=None, headers=None):
    req = urllib.request.Request(url, body, {"User-Agent": "profile-readme", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as res:
        return res.read().decode()


def graphql(query, **variables):
    out = json.loads(get("https://api.github.com/graphql",
                         json.dumps({"query": query, "variables": variables}).encode(),
                         {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"}))
    if out.get("errors"):
        raise RuntimeError(out["errors"])
    return out["data"]["user"]


def contributions():
    """Every day since the account was made, as {date: count}."""
    first = int(graphql("query($l:String!){user(login:$l){createdAt}}", l=LOGIN)["createdAt"][:4])
    days = {}
    for year in range(first, dt.date.today().year + 1):
        user = graphql(
            "query($l:String!,$a:DateTime!,$b:DateTime!){user(login:$l){contributionsCollection(from:$a,to:$b)"
            "{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}",
            l=LOGIN, a=f"{year}-01-01T00:00:00Z", b=f"{year}-12-31T23:59:59Z")
        for week in user["contributionsCollection"]["contributionCalendar"]["weeks"]:
            for day in week["contributionDays"]:
                days[day["date"]] = day["contributionCount"]
    today = dt.date.today().isoformat()
    return {d: n for d, n in sorted(days.items()) if d <= today}


def visits(last):
    """The counter's own number. Keeps the last one if the service is down."""
    try:
        page = get(f"https://komarev.com/ghpvc/?username={LOGIN}")
        found = [int(n.replace(",", "")) for n in re.findall(r">\s*([\d,]+)\s*</text>", page)]
        return max(found[-1], last)
    except Exception as err:
        print("visits unchanged:", err)
        return last


def streaks(days):
    longest = run = 0
    for n in days.values():
        run = run + 1 if n else 0
        longest = max(longest, run)
    # A day with nothing yet does not end the streak until it is over.
    counts = list(days.values())
    if counts and not counts[-1]:
        counts.pop()
    current = 0
    for n in reversed(counts):
        if not n:
            break
        current += 1
    return current, longest


LETTERS = None


def text(s, x, y, size, face, fill):
    """Outlined text, so it looks the same without web fonts."""
    global LETTERS
    LETTERS = LETTERS or json.loads((ROOT / "scripts" / "lettering.json").read_text())
    font, k, out = LETTERS[face], size / LETTERS[face]["upem"], ""
    for ch in s:
        adv, d = font["glyphs"][ch]
        if d:
            out += f'<path transform="translate({x:.1f} {y:g}) scale({k:.5f} {-k:.5f})" d="{d}"/>'
        x += adv * k
    return f'<g fill="{fill}">{out}</g>', x


def panel(data, theme, mobile):
    c = THEMES[theme]
    days = data["days"]
    w = 400 if mobile else 846
    weeks = 26 if mobile else 53
    pitch = w / weeks
    last = dt.date.fromisoformat(max(days))
    # Columns are weeks from Sunday, as on the GitHub calendar.
    start = last - dt.timedelta(days=(last.weekday() + 1) % 7 + 7 * (weeks - 1))
    shown = [(start + dt.timedelta(days=i)) for i in range((last - start).days + 1)]
    peak = sorted(days.get(d.isoformat(), 0) for d in shown if days.get(d.isoformat(), 0)) or [1]
    cap = peak[int((len(peak) - 1) * .92)]  # one huge day should not shrink the rest
    top, rest, dots, months, seen = 34, "", "", "", None
    for i, d in enumerate(shown):
        x, y = (i // 7 + .5) * pitch, top + (i % 7 + .5) * pitch
        n = days.get(d.isoformat(), 0)
        if n:
            r = pitch * (.2 + .27 * math.sqrt(min(n, cap) / cap))
            dots += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}"/>'
        else:
            rest += f"M{x:.1f} {y:.1f}h0"
        if i % 7 == 0 and d.month != seen:
            if d.day <= 7 and i // 7 < weeks - 2:
                months += text(d.strftime("%b"), x - pitch * .4, 18, 15, "sans", c["muted"])[0]
            seen = d.month
    body = (months + f'<path d="{rest}" stroke="{c["faint"]}" stroke-width="3" stroke-linecap="round"/>'
            f'<g fill="{AMBER}">{dots}</g>')
    y0 = top + 7 * pitch + 24
    h = round(y0 + (176 if mobile else 88))
    plural = lambda n: "day" if n == 1 else "days"
    year = sum(n for d, n in days.items() if d > (last - dt.timedelta(days=365)).isoformat())
    cells = [(f"{year:,}", "", "contributions in a year"),
             (str(data["current"]), plural(data["current"]), "current streak"),
             (str(data["longest"]), plural(data["longest"]), "longest streak"),
             (f"{data['visits']:,}", "", "profile visits")]
    for i, (num, unit, label) in enumerate(cells):
        x = (i % 2) * 212 if mobile else (0, 262, 470, 678)[i]
        y = y0 + (i // 2 * 86 if mobile else 0)
        art, end = text(num, x, y + 42, 42, "serif", c["ink"])
        body += art
        if unit:
            body += text(unit, end + 8, y + 42, 20, "serif", c["ink"])[0]
        body += text(label, x + 1, y + 68, 17, "sans", c["muted"])[0]
    label = (f"GitHub activity. {year:,} contributions in the last year. Current streak {data['current']} "
             f"{plural(data['current'])}, longest {data['longest']} {plural(data['longest'])}. "
             f"{data['visits']:,} profile visits.")
    return label, (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
                   f'role="img" aria-label="{label}"><title>{label}</title>{body}</svg>\n')


def main():
    data = json.loads(DATA.read_text()) if DATA.exists() else {"visits": 0}
    if "--cached" not in sys.argv:
        days = contributions()
        current, longest = streaks(days)
        recent = (dt.date.today() - dt.timedelta(days=380)).isoformat()
        data = {"visits": visits(data["visits"]), "current": current, "longest": longest,
                "days": {d: n for d, n in days.items() if d >= recent}}
        DATA.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    for theme in THEMES:
        for mobile in (False, True):
            label, art = panel(data, theme, mobile)
            (ROOT / "assets" / f"activity-{theme}{'-sm' if mobile else ''}.svg").write_text(art)
    # Images cannot be read aloud, so the numbers go in the alt text too.
    readme = ROOT / "README.md"
    if readme.exists():
        readme.write_text(re.sub(r'alt="GitHub activity\.[^"]*"', f'alt="{label}"', readme.read_text()))
    print(label)


if __name__ == "__main__":
    main()
