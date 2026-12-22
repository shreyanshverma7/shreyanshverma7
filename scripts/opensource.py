"""Writes the README's open source section from a list of pull requests.

Usage: python3 scripts/opensource.py prs.json

prs.json is a list of {repo, pr, state, merged_at, opened}. The words for each
pull request live in opensource.json; one without words stops the run, so
nothing unwritten reaches the profile. Closed, unmerged ones are left out.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
START, END = "<!-- open-source:start -->", "<!-- open-source:end -->"
OWNER = "shreyanshverma7"


def count(n, word):
    return f"{n} {word}" + ("" if n == 1 else "s")


def section(prs, words):
    merged, review, missing = [], [], []
    for p in sorted(prs, key=lambda p: p["opened"]):
        repo, number = p["repo"], int(p["pr"])
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
            sys.exit(f"Not a repository name: {repo!r}")
        if repo.split("/")[0].lower() == OWNER:
            continue
        if p["merged_at"]:
            group = merged
        elif p["state"] == "open":
            group = review
        else:
            continue
        key = f"{repo}#{number}"
        if key not in words["pulls"] or repo not in words["projects"]:
            missing.append(key)
            continue
        title, what = words["pulls"][key]
        url = f"https://github.com/{repo}/pull/{number}"
        group.append((repo, f"- **{words['projects'][repo]}**: [{title}]({url}). {what}"))
    if missing:
        sys.exit("Add words to scripts/opensource.json for: " + ", ".join(missing))
    if not merged and not review:
        sys.exit("No pull requests in the list; README left alone.")
    projects = len({repo for repo, _ in merged + review})
    parts = [f"{len(merged)} merged"] * bool(merged) + [f"{len(review)} in review"] * bool(review)
    out = [f"{count(len(merged) + len(review), 'pull request')} to {count(projects, 'project')} "
           f"by other people: {', '.join(parts)}."]
    for name, group in (("Merged", merged), ("In review", review)):
        if group:
            out += [f"### {name}", "\n".join(line for _, line in group)]
    return "\n\n".join(out)


def main():
    prs = json.loads(pathlib.Path(sys.argv[1]).read_text())
    words = json.loads((ROOT / "scripts/opensource.json").read_text())
    readme = ROOT / "README.md"
    text = readme.read_text()
    if text.count(START) != 1 or text.count(END) != 1:
        sys.exit("The open-source markers are missing from README.md.")
    head, rest = text.split(START)
    tail = rest.split(END)[1]
    new = f"{head}{START}\n{section(prs, words)}\n\n{END}{tail}"
    print("changed" if new != text else "no change")
    if new != text:
        readme.write_text(new)


main()
