"""Refresh the "Latest work" section of README.md.

Two sources: the newest lines of WORKLOG.md, and the public repositories
pushed to most recently. If GitHub can't be reached the script stops before
writing, so the README keeps its last good version.
"""
import json
import os
import re
import urllib.request
from datetime import datetime
from pathlib import Path

USER = "iamrajthakur"
MAX_ENTRIES = 5
MAX_REPOS = 5
ROOT = Path(__file__).resolve().parent.parent
START, END = "<!-- latest:start -->", "<!-- latest:end -->"
ENTRY = re.compile(r"^- (\d{4}-\d{2}(?:-\d{2})?): (.+)$", re.M)


def fetch_repos():
    request = urllib.request.Request(
        f"https://api.github.com/users/{USER}/repos?sort=pushed&per_page=100",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-updater"},
    )
    if token := os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def pretty(date):
    if len(date) == 7:
        return datetime.strptime(date, "%Y-%m").strftime("%b %Y")
    day = datetime.strptime(date, "%Y-%m-%d")
    return f"{day.day} {day:%b %Y}"


def render(worklog, repos):
    entries = sorted(ENTRY.findall(worklog), key=lambda e: e[0], reverse=True)
    lines = [f"- **{pretty(date)}:** {text}" for date, text in entries[:MAX_ENTRIES]]

    shown = [
        r for r in repos
        if not (r["fork"] or r["private"] or r["archived"]) and r["name"] != USER
    ]
    shown.sort(key=lambda r: r["pushed_at"] or "", reverse=True)
    if shown:
        lines += ["", "**Recently pushed on GitHub**", ""]
    for repo in shown[:MAX_REPOS]:
        line = f"- [{repo['name']}]({repo['html_url']})"
        if repo["description"]:
            line += f": {' '.join(repo['description'].split())}"
        details = [repo["language"], pretty(repo["pushed_at"][:10])]
        lines.append(f"{line} ({', '.join(d for d in details if d)})")
    return "\n".join(lines)


def replace_section(readme, body):
    before, rest = readme.split(START)
    _, after = rest.split(END)
    return f"{before}{START}\n{body}\n{END}{after}"


if __name__ == "__main__":
    readme = ROOT / "README.md"
    body = render((ROOT / "WORKLOG.md").read_text(), fetch_repos())
    readme.write_text(replace_section(readme.read_text(), body))
