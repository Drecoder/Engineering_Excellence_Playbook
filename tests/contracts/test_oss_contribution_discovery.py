"""Focused fixtures for discovery classification and provenance preservation."""

import runpy
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2] / "06_AgentZone/skills/oss-contribution-discovery"
shortlist = runpy.run_path(str(SKILL / "scripts/shortlist.py"))["shortlist"]


class OssContributionDiscoveryTests(unittest.TestCase):
    def test_all_paths_preserve_source_status_and_uncertainty(self):
        leads = [
            {"source_kind": "scanner", "source_ref": "snapshot:1", "eligibility": "incomplete"},
            {"source_kind": "capa", "source_ref": "finding:1", "upstream_cause": "confirmed"},
            {"source_kind": "requirement", "source_ref": "requirement:1",
             "maintainer_interest": "confirmed",
             "policy": {"status": "permitted", "source_ref": "policy:1"}},
        ]
        evidence = {item["path"]: item for row in shortlist(leads) for item in row["evidence"]}
        self.assertEqual(evidence["OSS1"]["eligibility"], "incomplete")
        self.assertEqual(evidence["OSS2"]["upstream_cause"], "suspected")
        self.assertEqual(evidence["OSS3"]["maintainer_interest"], "unknown")
        self.assertEqual(evidence["OSS3"]["policy"]["status"], "unknown")

    def test_confirmed_status_keeps_evidence(self):
        leads = [
            {"source_kind": "capa", "source_ref": "finding:2", "upstream_cause": "confirmed",
             "cause_evidence_ref": "verification:2"},
            {"source_kind": "requirement", "source_ref": "requirement:2",
             "maintainer_interest": "confirmed", "maintainer_ref": "discussion:2",
             "policy": {"status": "conditional", "source_ref": "policy:2", "reviewed_on": "2026-12-01"}},
        ]
        evidence = {item["path"]: item for row in shortlist(leads) for item in row["evidence"]}
        self.assertEqual(evidence["OSS2"]["upstream_cause"], "confirmed")
        self.assertEqual(evidence["OSS2"]["cause_evidence_ref"], "verification:2")
        self.assertEqual(evidence["OSS3"]["maintainer_interest"], "confirmed")
        self.assertEqual(evidence["OSS3"]["policy"]["status"], "conditional")

    def test_merge_preserves_all_sources_and_is_order_independent(self):
        shared = {"repository": "example/project", "opportunity_key": "issue:4",
                  "relationship_ref": "upstream:4"}
        scanner = {**shared, "source_kind": "scanner", "source_ref": "snapshot:4"}
        capa = {**shared, "repository": "Example/Project", "source_kind": "capa",
                "source_ref": "finding:4"}
        requirement = {**shared, "source_kind": "requirement", "source_ref": "requirement:4"}
        leads = [scanner, capa, requirement, scanner]
        result = shortlist(leads)
        self.assertEqual(result, shortlist(reversed(leads)))
        self.assertEqual(len(result), 1)
        self.assertCountEqual([row["source_ref"] for row in result[0]["evidence"]],
                              ["snapshot:4", "finding:4", "requirement:4"])

    def test_ambiguous_relationships_and_different_repositories_stay_separate(self):
        base = {"source_kind": "scanner", "source_ref": "snapshot:5",
                "repository": "example/project", "opportunity_key": "issue:5",
                "relationship_ref": "upstream:5"}
        missing = {**base, "source_kind": "capa", "source_ref": "finding:5",
                   "relationship_ref": None}
        other = {**base, "repository": "example/other"}
        self.assertEqual(len(shortlist([base, missing, other])), 3)

    def test_missing_provenance_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "original source reference"):
            shortlist([{"source_kind": "capa"}])
