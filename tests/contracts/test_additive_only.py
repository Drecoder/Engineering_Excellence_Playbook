"""
Contract tests for the additive-only check (schemas/additive_only_policy.v1.json,
tests/contracts/additive_only_reference.py). Every refusal has a case designed to fail, and each
allowed change has a case that must pass. The command-level cases feed recorded git output, since
the contract image has no git; the central gates run the same command on real pull requests.
"""

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from additive_only_reference import main, policy_errors, protected, violations  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
POLICY_PATH = ROOT / "schemas" / "additive_only_policy.v1.json"
POLICY = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
AGENT = POLICY["agents"][0]


def change(path, status="M", removed=0, added=(), old_path=None):
    c = {"status": status, "path": path, "removed": removed, "added_lines": list(added)}
    if old_path:
        c["old_path"] = old_path
    return c


class Policy(unittest.TestCase):
    def test_the_playbook_policy_is_valid(self):
        self.assertEqual(policy_errors(POLICY), [])

    def test_a_policy_without_agents_is_refused(self):
        self.assertTrue(policy_errors(dict(POLICY, agents=[])))

    def test_a_pattern_that_does_not_compile_is_refused(self):
        self.assertTrue(policy_errors(dict(POLICY, weakening_patterns=["("])))

    def test_protected_paths_cover_ci_quality_skills_and_contracts(self):
        for path in (".github/workflows/gates.yml", ".ci/quality.v1.json", "sub/.ci/quality.v1.json",
                     "06_AgentZone/skills/pr-hygiene/SKILL.md", "skills/BINDINGS.md", "AGENTS.md",
                     "pkg/AGENTS.md", "schemas/quality_policy.v1.json", "tests/gates/crap/cases.sh",
                     "CODEOWNERS"):
            self.assertTrue(protected(path, POLICY["protected_paths"]), path)

    def test_a_leading_double_star_also_matches_no_directory(self):
        self.assertTrue(protected("AGENTS.md", ["**/AGENTS.md"]))
        self.assertTrue(protected("a/b/AGENTS.md", ["**/AGENTS.md"]))
        self.assertFalse(protected("AGENTS.md.bak", ["**/AGENTS.md"]))

    def test_ordinary_source_is_not_protected(self):
        for path in ("src/orchestrator.ts", "README.md", "docs/POC_JOURNAL.md", "test/fence.test.ts"):
            self.assertFalse(protected(path, POLICY["protected_paths"]), path)


class Decisions(unittest.TestCase):
    def test_another_author_is_not_held(self):
        self.assertEqual(violations("Drecoder", [change(".github/workflows/gates.yml", "D")], POLICY), [])

    def test_adding_a_new_skill_is_allowed(self):
        self.assertEqual(violations(AGENT, [change("06_AgentZone/skills/defect-reproduction/SKILL.md", "A",
                                                   added=["# Defect Reproduction"])], POLICY), [])

    def test_appending_lines_to_an_existing_control_is_allowed(self):
        self.assertEqual(violations(AGENT, [change(".github/workflows/gates.yml",
                                                   added=["      - name: ASan", "        run: make asan"])], POLICY), [])

    def test_changes_outside_protected_paths_are_not_held(self):
        self.assertEqual(violations(AGENT, [change("src/x.cpp", removed=40), change("src/y.cpp", "D")], POLICY), [])

    def test_deleting_a_protected_file_is_refused(self):
        self.assertEqual(len(violations(AGENT, [change(".github/workflows/gates.yml", "D")], POLICY)), 1)

    def test_renaming_a_protected_file_is_refused(self):
        found = violations(AGENT, [change("06_AgentZone/skills/x/SKILL.md", "R", old_path="06_AgentZone/skills/pr-hygiene/SKILL.md")], POLICY)
        self.assertTrue(any("renames" in r for _, r in found))

    def test_renaming_a_file_out_of_a_protected_path_is_refused(self):
        self.assertTrue(violations(AGENT, [change("old/gates.yml", "R", old_path=".github/workflows/gates.yml")], POLICY))

    def test_changing_or_removing_an_existing_line_is_refused(self):
        found = violations(AGENT, [change(".ci/quality.v1.json", removed=1, added=['    "floor": 0.5,'])], POLICY)
        self.assertEqual(found, [(".ci/quality.v1.json", "removes or changes 1 existing line(s)")])

    def test_a_binary_change_is_refused(self):
        self.assertTrue(violations(AGENT, [change("schemas/x.bin", removed=None)], POLICY))

    def test_each_weakening_pattern_is_refused_when_added(self):
        samples = ["        continue-on-error: true", "    if: false", "      exclude-paths: src",
                   "      fixture-paths: src", "make test || true", "git commit --no-verify",
                   "skip: true", "it.skip('x')", "@unittest.skip('x')", "@pytest.mark.skip",
                   "\tt.Skip(\"x\")", "    if: ${{ false }}"]
        for line in samples:
            with self.subTest(line=line):
                self.assertTrue(violations(AGENT, [change(".github/workflows/gates.yml", added=[line])], POLICY))

    def test_weakening_patterns_outside_protected_paths_are_not_held(self):
        self.assertEqual(violations(AGENT, [change("src/x.ts", added=["it.skip('x')"])], POLICY), [])


def recorded(name_status, numstat, diffs=None):
    """A stand-in for git that answers from recorded output, by subcommand."""
    def run(*args):
        if "--name-status" in args:
            return name_status
        if "--numstat" in args:
            return numstat
        if "-U0" in args:
            return (diffs or {}).get(args[-1], "")
        raise AssertionError(f"unexpected git call {args}")
    return run


def decide(author, run):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = main(["x", str(POLICY_PATH), author, "base", "head"], run=run)
    return code, json.loads(out.getvalue())


APPENDED_JOB = "@@ -3,0 +4,2 @@ jobs:\n+  asan:\n+    runs-on: x\n"


class FromGitOutput(unittest.TestCase):
    def test_an_appended_job_is_allowed(self):
        run = recorded("M\t.github/workflows/gates.yml\n", "2\t0\t.github/workflows/gates.yml\n",
                       {".github/workflows/gates.yml": APPENDED_JOB})
        self.assertEqual(decide(AGENT, run), (0, {"author": AGENT, "decision": "ALLOW", "violations": []}))

    def test_a_changed_line_is_refused(self):
        run = recorded("M\t.ci/quality.v1.json\n", "1\t1\t.ci/quality.v1.json\n",
                       {".ci/quality.v1.json": '@@ -9 +9 @@\n-    "floor": 0.8,\n+    "floor": 0.5,\n'})
        code, result = decide(AGENT, run)
        self.assertEqual((code, result["decision"]), (1, "REFUSE"))

    def test_a_deleted_workflow_is_refused(self):
        code, result = decide(AGENT, recorded("D\t.github/workflows/gates.yml\n", "0\t3\t.github/workflows/gates.yml\n"))
        self.assertEqual((code, result["decision"]), (1, "REFUSE"))

    def test_a_renamed_skill_is_refused(self):
        run = recorded("R100\t06_AgentZone/skills/pr-hygiene/SKILL.md\t06_AgentZone/skills/x/SKILL.md\n",
                       "0\t0\t06_AgentZone/skills/{pr-hygiene => x}/SKILL.md\n")
        code, result = decide(AGENT, run)
        self.assertEqual((code, result["decision"]), (1, "REFUSE"))
        self.assertIn("renames", result["violations"][0]["reason"])

    def test_a_binary_change_is_refused(self):
        code, _ = decide(AGENT, recorded("M\tschemas/x.bin\n", "-\t-\tschemas/x.bin\n"))
        self.assertEqual(code, 1)

    def test_an_added_weakening_line_is_refused(self):
        run = recorded("M\t.github/workflows/gates.yml\n", "1\t0\t.github/workflows/gates.yml\n",
                       {".github/workflows/gates.yml": "@@ -3,0 +4 @@\n+    continue-on-error: true\n"})
        self.assertEqual(decide(AGENT, run)[0], 1)

    def test_source_edits_are_allowed(self):
        self.assertEqual(decide(AGENT, recorded("M\tsrc/a.c\n", "1\t1\tsrc/a.c\n"))[0], 0)

    def test_another_author_is_not_applicable(self):
        run = recorded("D\t.github/workflows/gates.yml\n", "0\t3\t.github/workflows/gates.yml\n")
        self.assertEqual(decide("Drecoder", run), (0, {"author": "Drecoder", "decision": "NOT_APPLICABLE", "violations": []}))

    def test_numstat_that_disagrees_with_name_status_fails_closed(self):
        self.assertEqual(decide(AGENT, recorded("M\t.ci/a.json\n", "1\t0\t.ci/b.json\n"))[0], 2)

    def test_a_change_without_numstat_fails_closed(self):
        self.assertEqual(decide(AGENT, recorded("M\t.ci/a.json\n", ""))[0], 2)

    def test_a_git_failure_fails_closed(self):
        def failing(*args):
            raise subprocess.CalledProcessError(128, ["git", *args])
        self.assertEqual(decide(AGENT, failing)[0], 2)

    def test_an_invalid_policy_fails_closed(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(dict(POLICY, agents=[]), f)
        try:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = main(["x", f.name, AGENT, "base", "head"], run=recorded("", ""))
        finally:
            Path(f.name).unlink()
        self.assertEqual(code, 2)

    def test_wrong_arguments_give_no_decision(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main(["x"]), 2)


if __name__ == "__main__":
    unittest.main()
