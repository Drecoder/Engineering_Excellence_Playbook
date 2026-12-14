"""
Contract tests for agent_identity.v1 (KAN-169), the Factory's provider-independent agent identity:
an owner-approved registry entry per agent (layer 1), and one record per action that carries its
authenticated execution identity (layer 2), its ticket, role, session and lease authorization
(layer 3), and its verifiable provenance (layer 4).

The vectors (schemas/examples/agent_identity/vectors.v1.json) cover Claude, Codex, GitHub Copilot
and a custom agent, expiration, revocation, reassignment, signer mismatch and unverified provenance.
Every registry entry and record in them is valid, every 'invalid' document is refused, and the
reference evaluator returns each case's expected outcome. Trust never comes from a commit email, a
Verified badge alone, or an agent's own declaration. Nothing enforces this contract yet.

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
from agent_identity_reference import CAPABILITIES, evaluate

SCHEMAS = Path(__file__).resolve().parents[2] / "schemas"
SCHEMA = json.loads((SCHEMAS / "agent_identity.v1.schema.json").read_text(encoding="utf-8"))
Draft202012Validator.check_schema(SCHEMA)
V = Draft202012Validator(SCHEMA, format_checker=FormatChecker())
VECTORS = json.loads((SCHEMAS / "examples/agent_identity/vectors.v1.json").read_text(encoding="utf-8"))
REGISTRY = {a["agent_id"]: a for a in VECTORS["registry"]}
PEOPLE = set(VECTORS["people"])


def errors(doc):
    return [e.message for e in V.iter_errors(doc)]


class Schema(unittest.TestCase):
    def test_every_registry_entry_is_valid(self):
        for entry in VECTORS["registry"]:
            self.assertEqual(errors(entry), [], entry["agent_id"])

    def test_every_case_record_is_valid(self):
        for case in VECTORS["cases"]:
            self.assertEqual(errors(case["record"]), [], case["name"])

    def test_every_invalid_document_is_refused(self):
        self.assertTrue(VECTORS["invalid"])
        for case in VECTORS["invalid"]:
            self.assertTrue(errors(case["doc"]), case["name"])

    def test_the_schema_and_the_reference_name_the_same_capabilities(self):
        caps = SCHEMA["$defs"]["agent"]["properties"]["capabilities"]
        self.assertEqual(set(caps["required"]), set(CAPABILITIES))
        self.assertEqual(set(caps["properties"]), set(CAPABILITIES))


class Evaluation(unittest.TestCase):
    def run_case(self, record):
        return evaluate(REGISTRY, PEOPLE, VECTORS["now"], record)

    def test_every_case_returns_its_expected_outcome(self):
        for case in VECTORS["cases"]:
            outcome, reasons = self.run_case(case["record"])
            self.assertEqual((outcome, reasons), (case["expect"]["outcome"], case["expect"]["reasons"]), case["name"])

    def test_the_cases_cover_every_provider_and_every_outcome(self):
        agents = {c["record"]["agent_id"] for c in VECTORS["cases"]}
        self.assertTrue({"claude-code", "codex-cloud", "copilot-coding-agent", "factory-builder"} <= agents)
        self.assertEqual({c["expect"]["outcome"] for c in VECTORS["cases"]}, {"verified", "unverified", "refused"})

    def test_commit_email_and_declarations_never_change_the_outcome(self):
        for case in VECTORS["cases"]:
            record = copy.deepcopy(case["record"])
            record["provenance"]["commit_author_email"] = "anyone@example.com"
            record["provenance"]["agent_declarations"] = ["verified", "trusted agent"]
            self.assertEqual(self.run_case(record), self.run_case(case["record"]), case["name"])

    def test_unknown_never_becomes_verified(self):
        for name in CAPABILITIES:
            agent = copy.deepcopy(REGISTRY["factory-builder"])
            agent["capabilities"][name] = "unknown"
            registry = {**REGISTRY, "factory-builder": agent}
            record = VECTORS["cases"][0]["record"]
            outcome, _ = evaluate(registry, PEOPLE, VECTORS["now"], record)
            if name in ("own_push_identity", "signer_unique_to_agent", "verifiable_session_link"):
                self.assertNotEqual(outcome, "verified", name)

    def test_a_refusal_outranks_every_other_reason(self):
        record = copy.deepcopy(VECTORS["cases"][3]["record"])  # Codex today: unverified
        record["authorization"]["revoked"] = True
        record["authorization"]["revoked_at"] = "2026-12-14T12:10:00Z"
        self.assertEqual(self.run_case(record), ("refused", ["authorization_revoked"]))


if __name__ == "__main__":
    unittest.main()
