"""Validate append-only CAPA observations against the findings register."""

import argparse
import json
import re
from datetime import date
from pathlib import Path

from journal_append_only import entries, violations


GITHUB_REPO = r"https://github\.com/[\w.-]+/[\w.-]+"
ENTRY = re.compile(
    r"## (?P<date>\d{4}-\d{2}-\d{2}): (?P<finding>F-\d{4}) — \S[^\n]*\n\n"
    rf"- PR: <{GITHUB_REPO}/pull/[1-9]\d*>\n"
    r"- Revision: [0-9a-f]{40}\n"
    rf"- CI: <{GITHUB_REPO}/actions/runs/[1-9]\d*"
    r"(?:/(?:attempts|job)/[1-9]\d*)?>\n"
    r"- Observation: \S[^\n]*"
)
TITLE = "# CAPA evidence history"


def validate(base, head, finding_ids):
    """Return contract violations without altering the journal or register."""
    errors = violations(base, head)
    if head is None:
        return errors or ["the CAPA evidence log is missing"]

    blocks = entries(head)
    preamble = head.split("\n## ", 1)[0].strip()
    if preamble != TITLE:
        errors.append("expected only the CAPA evidence title before the first entry")
    for heading, block in blocks:
        match = ENTRY.fullmatch(block)
        if not match:
            errors.append(f"{heading}: invalid evidence format")
            continue
        try:
            date.fromisoformat(match["date"])
        except ValueError:
            errors.append(f"{heading}: invalid observation date")
        if match["finding"] not in finding_ids:
            errors.append(f"{heading}: unknown CAPA finding")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("head", type=Path)
    parser.add_argument("register", type=Path)
    args = parser.parse_args()
    base, head = (
        path.read_text(encoding="utf-8") if path.is_file() else None
        for path in (args.base, args.head)
    )
    register = json.loads(args.register.read_text(encoding="utf-8"))
    errors = validate(base, head, {finding["id"] for finding in register["findings"]})
    for error in errors:
        print(f"::error::CAPA evidence: {error}")
    if not errors:
        print("CAPA evidence: append-only history and finding references verified")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
