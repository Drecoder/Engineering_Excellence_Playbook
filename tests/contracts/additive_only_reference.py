"""
The additive-only check (AGENTS.md, Agent Rules; schemas/additive_only_policy.v1.json).

A pull request by an agent the policy lists may add lines and files under a protected path. It
may not remove or change an existing line, delete or rename a file there, change a binary file
there, or add a line that matches a weakening pattern. Everything is decided from the diff, so the
check is deterministic and an agent's description of its change is never read.

    python tests/contracts/additive_only_reference.py POLICY AUTHOR BASE HEAD

runs git in the current directory, prints the canonical result and exits 0 (allowed or not
applicable), 1 (refused) or 2 (no decision: bad input, unparseable git output or a git failure,
which fails closed). The diff parsing is tested from recorded git output (test_additive_only.py);
the central gates run the command against the real pull request.
"""

import fnmatch
import json
import re
import subprocess
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

SCHEMA = Path(__file__).resolve().parents[2] / "schemas" / "additive_only_policy.v1.schema.json"


def policy_errors(policy):
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    errors = [e.message for e in Draft202012Validator(schema).iter_errors(policy)]
    for pattern in policy.get("weakening_patterns", []) if isinstance(policy, dict) else []:
        try:
            re.compile(pattern)
        except re.error as exc:
            errors.append(f"weakening pattern {pattern!r} does not compile: {exc}")
    return errors


def protected(path, patterns):
    """True if a repository-relative path matches a pattern; '**/' also matches no directory."""
    for pattern in patterns:
        candidates = [pattern]
        while candidates[-1].startswith("**/"):
            candidates.append(candidates[-1][3:])
        if any(fnmatch.fnmatchcase(path, c) for c in candidates):
            return True
    return False


def violations(author, changes, policy):
    """Each refused change, sorted. A change is a dict with status (A, M, D or R), path,
    old_path (renames), removed (an int, or None for a binary file) and added_lines."""
    if author not in policy["agents"]:
        return []
    weakening = [re.compile(p) for p in policy["weakening_patterns"]]
    found = []
    for c in changes:
        paths = [c["path"]] + ([c["old_path"]] if c.get("old_path") else [])
        if not any(protected(p, policy["protected_paths"]) for p in paths):
            continue
        where = c["path"]
        if c["status"] == "D":
            found.append((where, "deletes a file under a protected path"))
            continue
        if c["status"] == "R":
            found.append((where, f"renames {c['old_path']} under a protected path"))
        if c.get("removed") is None:
            found.append((where, "changes a binary file under a protected path, which cannot be shown to be additive"))
            continue
        if c["removed"] > 0:
            found.append((where, f"removes or changes {c['removed']} existing line(s)"))
        for line in c.get("added_lines", []):
            for w in weakening:
                if w.search(line):
                    found.append((where, f"adds a line matching the weakening pattern {w.pattern!r}"))
    return sorted(set(found))


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def parse_changes(name_status, numstat, diff_of):
    """Change dicts from `git diff -M --name-status` and `--numstat` output; diff_of(change)
    returns that change's `git diff -M -U0` text, whose added lines are read."""
    statuses = {}
    for line in name_status.splitlines():
        parts = line.split("\t")
        kind = parts[0][0]
        if kind == "R":
            statuses[parts[2]] = {"status": "R", "path": parts[2], "old_path": parts[1]}
        else:
            statuses[parts[-1]] = {"status": {"D": "D", "A": "A"}.get(kind, "M"), "path": parts[-1]}
    for line in numstat.splitlines():
        _added, removed, name = line.split("\t", 2)
        if " => " in name:  # a rename: old => new, or a{b => c}d
            name = re.sub(r"\{[^{}]* => ([^{}]*)\}", r"\1", name).split(" => ")[-1]
        if name not in statuses:
            raise ValueError(f"numstat names {name!r}, which name-status does not list")
        statuses[name]["removed"] = None if removed == "-" else int(removed)
    for c in statuses.values():
        if "removed" not in c:
            raise ValueError(f"no numstat line for {c['path']!r}")
        if c["status"] != "D":
            c["added_lines"] = [l[1:] for l in diff_of(c).splitlines() if l.startswith("+") and not l.startswith("+++")]
    return list(statuses.values())


def changes_between(base, head, run=None):
    """The diff from base to head, with renames detected, as change dicts."""
    run = run or git
    return parse_changes(
        run("diff", "-M", "--name-status", base, head),
        run("diff", "-M", "--numstat", base, head),
        lambda c: run("diff", "-M", "-U0", base, head, "--", *(p for p in (c.get("old_path"), c["path"]) if p)))


def main(argv, run=None):
    if len(argv) != 5:
        print("usage: additive_only_reference.py POLICY AUTHOR BASE HEAD", file=sys.stderr)
        return 2
    policy_path, author, base, head = argv[1:]
    try:
        policy = json.loads(Path(policy_path).read_text(encoding="utf-8"))
        problems = policy_errors(policy)
        if problems:
            print(json.dumps({"decision": "ERROR", "problems": problems}, sort_keys=True))
            return 2
        found = violations(author, changes_between(base, head, run), policy)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(json.dumps({"decision": "ERROR", "problems": [str(exc)]}, sort_keys=True))
        return 2
    applies = author in policy["agents"]
    decision = "REFUSE" if found else ("ALLOW" if applies else "NOT_APPLICABLE")
    print(json.dumps({"author": author, "decision": decision,
                      "violations": [{"path": p, "reason": r} for p, r in found]}, sort_keys=True))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
