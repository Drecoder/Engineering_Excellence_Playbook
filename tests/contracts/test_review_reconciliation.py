"""
PR review feedback reconciliation vectors (KAN-170; rule in
06_AgentZone/skills/pr-hygiene/SKILL.md, Reconcile review feedback).

The reference is a specification aid for the Factory cycle's review reconciliation, not an
enforcement point. Each case is deterministic: no clock, network or files beyond the vectors.

    docker run --rm -v "$PWD:/work:ro" playbook-antipattern-toolchain \
        python -m unittest discover -s tests/contracts -v
"""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_reconciliation_reference import check_row, findings, publish, readiness

ROOT = Path(__file__).resolve().parents[2]
VECTORS = json.loads((ROOT / "schemas/examples/review_reconciliation/vectors.v1.json").read_text(encoding="utf-8"))
TICKETS = {key: set(keys) for key, keys in VECTORS["tickets"].items()}
ROWS = {case["id"]: case["row"] for case in VECTORS["rows"]}


class ReviewReconciliationTests(unittest.TestCase):
    def test_classification_keeps_source_and_never_drops_mandatory_feedback(self):
        for case in VECTORS["classification"]:
            with self.subTest(case["id"]):
                found = findings("o/r", 1, case["items"], VECTORS["marker_prefix"])
                self.assertEqual([f["key"] for f in found], case["expected"])
                for f in found:
                    self.assertTrue(f["source_id"] and f["reviewer"] and f["created_at"] and f["head"])

    def test_each_disposition_needs_its_evidence(self):
        for case in VECTORS["rows"]:
            with self.subTest(case["id"]):
                self.assertEqual(check_row(case["row"], TICKETS, VECTORS["head"]), case["errors"])

    def test_every_supported_disposition_is_exercised(self):
        used = {row["disposition"] for row in ROWS.values()}
        self.assertLessEqual({"addressed", "deferred", "rejected", "owner_decision", "blocked"}, used)

    def test_readiness_requires_every_finding_dispositioned_and_acknowledged(self):
        for case in VECTORS["readiness"]:
            with self.subTest(case["id"]):
                ledger = {ROWS[r]["key"]: ROWS[r] for r in case["ledger"]}
                got = readiness(case["findings"], ledger, TICKETS, case.get("head", VECTORS["head"]),
                                case["latest_watermark"], case["reconciled_watermark"], set(case["acked"]))
                self.assertEqual(list(got), case["expected"])

    def test_publication_is_idempotent_and_never_bypasses_the_writer(self):
        for case in VECTORS["publication"]:
            with self.subTest(case["id"]):
                got = publish(case["keys"], case["watermark"], case["comments"], case["writer_authorized"],
                              VECTORS["marker_prefix"])
                self.assertEqual(list(got), case["expected"])

    def test_today_corrections_change_only_the_wording_or_the_ticket(self):
        before, after = ROWS["today-217-r1-as-posted"], ROWS["today-217-r1-corrected"]
        self.assertEqual({k: v for k, v in before.items() if k != "ack_text"},
                         {k: v for k, v in after.items() if k != "ack_text"})


if __name__ == "__main__":
    unittest.main()
