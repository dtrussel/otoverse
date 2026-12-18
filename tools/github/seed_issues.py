#!/usr/bin/env python3
"""Publish docs/backlog.md as GitHub issues (and create the labels it uses).

Idempotent: issues whose title already exists are skipped.
Usage: python3 tools/github/seed_issues.py [--dry-run]
Requires an authenticated `gh` CLI with write access to the repository.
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


def gh(*args: str) -> str:
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    issues = parse((ROOT / "docs/backlog.md").read_text())

    if args.dry_run:
        for i in issues:
            print(f"- {i['title']}  [{', '.join(i['labels'])}]")
        return

    existing_labels = {l["name"] for l in json.loads(gh("label", "list", "--limit", "200", "--json", "name"))}
    for name in sorted({l for i in issues for l in i["labels"]} | set(LABEL_COLORS)):
        if name not in existing_labels:
            gh("label", "create", name, "--color", LABEL_COLORS.get(name, "cccccc"))
            print(f"created label {name}")

    titles = {i["title"] for i in json.loads(gh("issue", "list", "--state", "all", "--limit", "500", "--json", "title"))}
    for issue in issues:
        if issue["title"] in titles:
            print(f"skip (exists): {issue['title']}")
            continue
        cmd = ["issue", "create", "--title", issue["title"], "--body", issue["body"]]
        for label in issue["labels"]:
            cmd += ["--label", label]
        print(gh(*cmd).strip())


if __name__ == "__main__":
    main()
