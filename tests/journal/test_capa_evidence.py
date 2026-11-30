import unittest

from capa_evidence import TITLE, validate


def observation(finding="F-0043", run=123, day="2026-11-29"):
    return (
        f"\n\n## {day}: {finding} — Scan {run}\n\n"
        "- PR: <https://github.com/example/repo/pull/7>\n"
        f"- Revision: {'a' * 40}\n"
        f"- CI: <https://github.com/example/repo/actions/runs/{run}/job/456>\n"
        "- Observation: The dependency scan failed.\n"
    )


class EvidenceHistory(unittest.TestCase):
    def setUp(self):
        self.ids = {"F-0043"}
        self.first = TITLE + observation()
        self.second = self.first + observation(run=124)

    def test_accepts_two_observations_for_one_finding(self):
        self.assertEqual(validate(self.first, self.second, self.ids), [])
        self.assertEqual(validate(None, self.second, self.ids), [])

    def test_rejects_edit(self):
        changed = self.second.replace("scan failed", "scan passed", 1)
        self.assertTrue(validate(self.first, changed, self.ids))

    def test_rejects_deleted_entry_or_log(self):
        self.assertTrue(validate(self.second, self.first, self.ids))
        self.assertTrue(validate(self.second, None, self.ids))

    def test_rejects_reordering(self):
        reordered = TITLE + observation(run=124) + observation()
        self.assertTrue(validate(self.second, reordered, self.ids))

    def test_rejects_unknown_finding(self):
        errors = validate(self.first, self.first + observation("F-9999"), self.ids)
        self.assertIn("## 2026-11-29: F-9999 — Scan 123: unknown CAPA finding", errors)

    def test_rejects_invalid_or_incomplete_evidence(self):
        for invalid in (
            TITLE + observation(day="2026-02-30"),
            self.first.replace("a" * 40, "a" * 7),
            self.first.replace("/actions/runs/", "/issues/"),
            self.first.rsplit("- Observation:", 1)[0],
            self.first.replace("/pull/7", "/issues/7"),
        ):
            with self.subTest(invalid=invalid):
                self.assertTrue(validate(None, invalid, self.ids))
