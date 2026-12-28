"""
Contract tests for registry/agents.v1.json (KAN-169 slice 2), the owner-approved agent identity
registry. Each entry is an agent_identity.v1 agent document.

Three facts stay separate. Registration (this file, approved by the owner's review) says who an
agent is. Capability (each entry's capabilities) says what evidence its provider can give, set only
from evidence read in the Factory's own repositories; anything not observed is 'unknown'.
Authorization (ticket, role, session, lease) lives only in the orchestrator's lease state and in
action records. So the registry carries no authorization, and registration alone never makes an
action verified. Nothing enforces the registry yet.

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

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = json.loads((ROOT / "schemas/agent_identity.v1.schema.json").read_text(encoding="utf-8"))
V = Draft202012Validator(SCHEMA, format_checker=FormatChecker())
REGISTRY_FILE = json.loads((ROOT / "registry/agents.v1.json").read_text(encoding="utf-8"))
AGENTS = REGISTRY_FILE["agents"]
BY_ID = {a["agent_id"]: a for a in AGENTS}
OWNER = "Drecoder"


class Registry(unittest.TestCase):
    def test_the_file_holds_only_a_description_and_agents(self):
        self.assertEqual(set(REGISTRY_FILE), {"description", "agents"})
        self.assertTrue(AGENTS)

    def test_every_entry_is_a_valid_agent_document(self):
        for entry in AGENTS:
            self.assertEqual(entry.get("kind"), "agent", entry.get("agent_id"))
            self.assertEqual([e.message for e in V.iter_errors(entry)], [], entry["agent_id"])

    def test_agent_ids_are_unique(self):
        ids = [a["agent_id"] for a in AGENTS]
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_entry_is_approved_by_the_owner(self):
        for entry in AGENTS:
            self.assertEqual(entry["approved_by"], OWNER, entry["agent_id"])

    def test_the_authorized_participants_are_registered(self):
        self.assertTrue({"claude-code", "codex-cloud", "copilot-coding-agent"} <= set(BY_ID))

    def test_codex_capabilities_stay_unknown(self):
        codex = BY_ID["codex-cloud"]
        self.assertEqual(set(codex["capabilities"].values()), {"unknown"})
        self.assertEqual(codex["signers"], [])
        self.assertEqual(codex["push_principals"], [])

    def test_claude_code_capabilities_match_the_observed_evidence(self):
        caps = BY_ID["claude-code"]["capabilities"]
        self.assertEqual(caps["own_push_identity"], "unsupported")  # every push arrives as the owner
        self.assertEqual(caps["commit_signing"], "supported")  # every commit Verified
        self.assertEqual(caps["signer_unique_to_agent"], "unsupported")  # one key for the whole product
        self.assertEqual([s["scope"] for s in BY_ID["claude-code"]["signers"]], ["product"])

    def test_the_stub_builder_is_registered_with_nothing_proven(self):
        stub = BY_ID["factory-stub-builder"]
        self.assertEqual((stub["provider"], stub["class"], stub["status"]), ("factory", "custom", "active"))
        self.assertEqual(stub["capabilities"], {name: "unknown" for name in CAPABILITIES})
        self.assertEqual(stub["signers"], [])
        self.assertEqual(stub["push_principals"], [])

    def test_the_model_builder_is_not_registered_through_the_stub(self):
        """The model Builder (KAN-15) needs its own entry and its own evidence."""
        self.assertNotIn("factory-builder", BY_ID)

    def test_no_person_is_a_push_principal(self):
        for entry in AGENTS:
            self.assertNotIn(OWNER, entry["push_principals"], entry["agent_id"])


class RegistrationGrantsNoAuthority(unittest.TestCase):
    def test_an_entry_cannot_carry_authorization(self):
        for field in ("authorization", "lease_token", "permissions", "role", "ticket"):
            entry = copy.deepcopy(AGENTS[0])
            entry[field] = "x"
            self.assertTrue(list(V.iter_errors(entry)), field)

    def test_no_registered_agent_is_verified_on_todays_evidence(self):
        """The most favourable record each entry's registered evidence allows, even with a current
        lease, stays unverified. When a capability is shown with evidence and its entry changes in a
        reviewed PR, this test has to change with it, so the review sees the agent become verifiable."""
        for entry in AGENTS:
            signer = entry["signers"][0] if entry["signers"] else None
            record = {
                "schema_version": "agent_identity.v1", "kind": "action", "action_id": "act-reg",
                "agent_id": entry["agent_id"],
                "execution": {"principal_type": "unknown", "principal": "unknown", "authenticated_by": "provider", "session_id": "s-1"},
                "authorization": {"ticket": "KAN-169", "role": "builder", "session_id": "s-1", "lease_token": "lease-1",
                                  "lease_holder": entry["agent_id"], "issued_at": "2026-12-14T12:00:00Z",
                                  "expires_at": "2026-12-14T13:00:00Z", "revoked": False},
                "provenance": {"repository": "Drecoder/factory-sandbox", "action": "push", "commit_sha": "0" * 40,
                               "push_actor": entry["push_principals"][0] if entry["push_principals"] else OWNER,
                               "signature": ({"status": "verified", "verified_by": "factory_verifier",
                                              "signer": {k: v for k, v in signer.items() if k != "scope"}}
                                             if signer else {"status": "absent", "verified_by": "none"})},
            }
            self.assertEqual([e.message for e in V.iter_errors(record)], [], entry["agent_id"])
            outcome, _ = evaluate(BY_ID, {OWNER}, "2026-12-14T12:30:00Z", record)
            self.assertNotEqual(outcome, "verified", entry["agent_id"])

    def test_a_stub_builder_push_through_the_factory_app_is_refused(self):
        """Even with a current lease and a push by the Factory App, the stub Builder's push is refused
        until evidence supports a reviewed change to its entry (KAN-169 G1 amendment)."""
        record = {
            "schema_version": "agent_identity.v1", "kind": "action", "action_id": "act-stub",
            "agent_id": "factory-stub-builder",
            "execution": {"principal_type": "unknown", "principal": "unknown", "authenticated_by": "platform", "session_id": "s-1"},
            "authorization": {"ticket": "KAN-59", "role": "builder", "session_id": "s-1", "lease_token": "lease-1",
                              "lease_holder": "factory-stub-builder", "issued_at": "2026-12-28T12:00:00Z",
                              "expires_at": "2026-12-28T13:00:00Z", "revoked": False},
            "provenance": {"repository": "Drecoder/factory-sandbox", "action": "push", "commit_sha": "0" * 40,
                           "push_actor": "ddi-factory[bot]",
                           "signature": {"status": "verified", "verified_by": "factory_verifier",
                                         "signer": {"type": "github", "github_account": "ddi-factory[bot]"}}},
        }
        self.assertEqual([e.message for e in V.iter_errors(record)], [])
        self.assertEqual(evaluate(BY_ID, {OWNER}, "2026-12-28T12:30:00Z", record),
                         ("refused", ["signer_mismatch", "push_principal_mismatch"]))


if __name__ == "__main__":
    unittest.main()
