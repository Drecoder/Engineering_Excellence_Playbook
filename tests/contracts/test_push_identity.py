"""
Push identity vectors for agent_identity.v1 (KAN-169 slice 3; design in
06_AgentZone/13_Authenticated_Push_Identity.md).

Each case is one push judged in two steps:
  1. the registry gate: the verifier refuses to evaluate unless it holds the pinned, owner-approved
     registry revision (fail closed when it is unavailable, older, or altered);
  2. the existing reference evaluator, agent_identity_reference.evaluate(), unchanged.

Cases marked "current" run against the real registry/agents.v1.json; cases marked "target" run
against the illustrative registry in the vectors file, which shows what would have to be true for a
push to be verified. It is not evidence, and no current case may come out verified. Nothing enforces
any of this yet.

    docker run --rm -v "$PWD:/work:ro" playbook-antipattern-toolchain \
        python -m unittest discover -s tests/contracts -v
"""

import copy
import json
import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agent_identity_reference import evaluate
from push_identity_reference import judge_push, registry_gate

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = json.loads((ROOT / "schemas/agent_identity.v1.schema.json").read_text(encoding="utf-8"))
V = Draft202012Validator(SCHEMA, format_checker=FormatChecker())
VECTORS = json.loads((ROOT / "schemas/examples/agent_identity/push_vectors.v1.json").read_text(encoding="utf-8"))
REAL = json.loads((ROOT / "registry/agents.v1.json").read_text(encoding="utf-8"))
REGISTRIES = {
    "current": {a["agent_id"]: a for a in REAL["agents"]},
    "target": {a["agent_id"]: a for a in VECTORS["target_registry"]["agents"]},
}
PEOPLE = set(VECTORS["people"])
PINNED = VECTORS["pinned_registry"]
REVISION_REASONS = {"registry_unavailable", "registry_revision_stale", "registry_digest_mismatch"}


def errors(doc):
    return [e.message for e in V.iter_errors(doc)]


def run(case, record=None):
    return judge_push(PINNED, case["presented_registry"], REGISTRIES[case["registry"]], PEOPLE,
                      VECTORS["now"], record or case["record"])


class Shape(unittest.TestCase):
    def test_every_record_and_target_entry_is_valid_agent_identity_v1(self):
        for entry in VECTORS["target_registry"]["agents"]:
            self.assertEqual(errors(entry), [], entry["agent_id"])
        for case in VECTORS["cases"]:
            self.assertEqual(errors(case["record"]), [], case["name"])

    def test_every_case_names_a_known_registry(self):
        for case in VECTORS["cases"]:
            self.assertIn(case["registry"], REGISTRIES, case["name"])


class Outcomes(unittest.TestCase):
    def test_every_case_returns_its_expected_outcome(self):
        for case in VECTORS["cases"]:
            self.assertEqual(run(case), (case["expect"]["outcome"], case["expect"]["reasons"]), case["name"])

    def test_past_the_gate_the_outcome_is_the_existing_evaluator(self):
        for case in VECTORS["cases"]:
            if case["presented_registry"] == PINNED:
                expected = evaluate(REGISTRIES[case["registry"]], PEOPLE, VECTORS["now"], case["record"])
                self.assertEqual(run(case), expected, case["name"])

    def test_no_push_is_verified_on_todays_registry(self):
        for case in VECTORS["cases"]:
            if case["registry"] == "current":
                self.assertNotEqual(run(case)[0], "verified", case["name"])

    def test_commit_email_and_declarations_never_change_the_outcome(self):
        for case in VECTORS["cases"]:
            record = copy.deepcopy(case["record"])
            record["provenance"]["commit_author_email"] = "anyone@example.com"
            record["provenance"]["agent_declarations"] = ["verified", "trusted agent"]
            self.assertEqual(run(case, record), run(case), case["name"])


class RegistryGate(unittest.TestCase):
    def test_only_the_pinned_revision_passes(self):
        self.assertEqual(registry_gate(PINNED, copy.deepcopy(PINNED)), [])
        self.assertEqual(registry_gate(PINNED, None), ["registry_unavailable"])
        older = dict(PINNED, commit="0" * 40)
        self.assertEqual(registry_gate(PINNED, older), ["registry_revision_stale"])
        altered = dict(PINNED, sha256="0" * 64)
        self.assertEqual(registry_gate(PINNED, altered), ["registry_digest_mismatch"])

    def test_a_gate_refusal_wins_over_a_push_that_would_verify(self):
        verified = [c for c in VECTORS["cases"] if c["expect"]["outcome"] == "verified"]
        self.assertTrue(verified)
        for case in verified:
            for presented in (None, dict(PINNED, commit="0" * 40), dict(PINNED, sha256="0" * 64)):
                outcome, reasons = run(dict(case, presented_registry=presented))
                self.assertEqual(outcome, "refused", case["name"])
                self.assertTrue(set(reasons) <= REVISION_REASONS, case["name"])


class Coverage(unittest.TestCase):
    def outcomes(self):
        return [(c, run(c)) for c in VECTORS["cases"]]

    def test_the_cases_cover_every_participant_and_the_factory_writer(self):
        agents = {c["record"]["agent_id"] for c in VECTORS["cases"]}
        self.assertTrue({"claude-code", "codex-cloud", "copilot-coding-agent", "factory-builder"} <= agents)
        writer = VECTORS["writer"]
        self.assertTrue(any(c["record"]["provenance"]["push_actor"] == writer for c in VECTORS["cases"]))

    def test_every_fail_closed_condition_has_a_case(self):
        seen = {r for _, (_, reasons) in self.outcomes() for r in reasons}
        required = {
            "unknown_agent", "signer_mismatch", "registry_unavailable", "registry_revision_stale",
            "registry_digest_mismatch", "authorization_expired", "authorization_revoked",
            "lease_reassigned", "push_principal_mismatch", "signature_not_verified",
            "execution_not_authenticated", "signer_not_unique_to_agent", "push_as_person",
        }
        self.assertEqual(required - seen, set())

    def test_a_push_signed_only_by_the_shared_writer_is_not_attributed(self):
        writer = VECTORS["writer"]
        shared = [c for c in VECTORS["cases"]
                  if c["record"]["provenance"]["signature"].get("signer", {}).get("github_account") == writer]
        self.assertTrue(shared)
        for case in shared:
            self.assertNotEqual(run(case)[0], "verified", case["name"])

    def test_codex_stays_unknown_in_the_target_registry(self):
        codex = REGISTRIES["target"]["codex-cloud"]
        self.assertEqual(set(codex["capabilities"].values()), {"unknown"})
        self.assertEqual((codex["signers"], codex["push_principals"]), ([], []))
        for case in VECTORS["cases"]:
            if case["record"]["agent_id"] == "codex-cloud":
                self.assertNotEqual(run(case)[0], "verified", case["name"])

    def test_the_target_registry_is_marked_illustrative_and_is_not_the_real_one(self):
        self.assertIn("Illustrative", VECTORS["target_registry"]["description"])
        self.assertNotEqual(REGISTRIES["target"], REGISTRIES["current"])
        for entry in REAL["agents"]:
            self.assertEqual(entry["push_principals"], [], entry["agent_id"])


if __name__ == "__main__":
    unittest.main()
