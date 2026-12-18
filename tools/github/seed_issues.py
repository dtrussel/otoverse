#!/usr/bin/env python3
"""Publish docs/backlog.md as GitHub issues (and create the labels it uses).

Idempotent: issues whose title already exists are skipped.
Usage: python3 tools/github/seed_issues.py [--dry-run]
Requires an authenticated `gh` CLI with write access to the repository
(uses the REST API via `gh api`; the target repo is the `origin` remote).
"""

import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LABEL_COLORS = {
    "needs-triage": "ededed",
    "needs-info": "d4c5f9",
    "ready-for-agent": "0e8a16",
    "ready-for-human": "1d76db",
    "wontfix": "ffffff",
    "roadmap": "5319e7",
    "science": "c2e0c6",
    "geometry": "fbca04",
    "ux": "bfdadc",
    "accessibility": "0052cc",
    "performance": "f9d0c4",
    "implants": "e99695",
}


def parse(text: str) -> list[dict]:
    issues = []
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        title, _, rest = block.partition("\n")
        match = re.search(r"^Labels: (.+)$", rest, flags=re.M)
        labels = [label.strip() for label in match.group(1).split(",")] if match else []
        body = re.sub(r"^Labels: .+\n", "", rest, flags=re.M).strip()
        issues.append({"title": title.strip(), "labels": labels, "body": body})
    return issues


def gh_api(path: str, *fields: str, method: str = "GET") -> list | dict:
    args = ["gh", "api", "-X", method, path]
    for field in fields:
        args += ["-f", field]
    out = subprocess.run(args, check=True, capture_output=True, text=True).stdout
    return json.loads(out) if out.strip() else {}


def repo_slug() -> str:
    """owner/name of the `origin` remote."""
    url = subprocess.run(
        ["git", "remote", "get-url", "origin"], check=True, capture_output=True, text=True, cwd=ROOT
    ).stdout.strip()
    match = re.search(r"github\.com[:/]([^/]+/[^/.]+?)(?:\.git)?/?$", url)
    if not match:
        raise SystemExit(f"origin is not a GitHub remote: {url}")
    return match.group(1)


def paged(path: str) -> list:
    items, page = [], 1
    while True:
        batch = gh_api(f"{path}{'&' if '?' in path else '?'}per_page=100&page={page}")
        items += batch
        if len(batch) < 100:
            return items
        page += 1


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    issues = parse((ROOT / "docs/backlog.md").read_text())

    if args.dry_run:
        for i in issues:
            print(f"- {i['title']}  [{', '.join(i['labels'])}]")
        return

    repo = f"repos/{repo_slug()}"
    existing_labels = {label["name"] for label in paged(f"{repo}/labels")}
    for name in sorted({l for i in issues for l in i["labels"]} | set(LABEL_COLORS)):
        if name not in existing_labels:
            gh_api(f"{repo}/labels", f"name={name}", f"color={LABEL_COLORS.get(name, 'cccccc')}", method="POST")
            print(f"created label {name}")

    titles = {i["title"] for i in paged(f"{repo}/issues?state=all") if "pull_request" not in i}
    for issue in issues:
        if issue["title"] in titles:
            print(f"skip (exists): {issue['title']}")
            continue
        fields = [f"title={issue['title']}", f"body={issue['body']}"]
        fields += [f"labels[]={label}" for label in issue["labels"]]
        created = gh_api(f"{repo}/issues", *fields, method="POST")
        print(f"#{created['number']} {created['title']}")


if __name__ == "__main__":
    main()
