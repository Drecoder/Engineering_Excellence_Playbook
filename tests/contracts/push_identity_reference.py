"""
Reference judgement of one push (KAN-169 slice 3; design in
06_AgentZone/13_Authenticated_Push_Identity.md). A specification aid, not an enforcement point.

The verifier judges a push only against the owner-approved registry revision it is pinned to. The
registry gate runs first and fails closed; past it, the outcome is exactly the existing reference
evaluator's, unchanged. A revision is {"commit": <EEP commit>, "sha256": <digest of
registry/agents.v1.json at that commit>}. Pure: no clock, network or files.
"""

from agent_identity_reference import evaluate


def registry_gate(pinned: dict, presented: dict | None) -> list[str]:
    """Reasons to refuse before any evaluation; [] when the presented registry is the pinned one."""
    if presented is None:
        return ["registry_unavailable"]
    if presented.get("commit") != pinned["commit"]:
        return ["registry_revision_stale"]
    if presented.get("sha256") != pinned["sha256"]:
        return ["registry_digest_mismatch"]
    return []


def judge_push(pinned: dict, presented: dict | None, registry: dict, people: set, now: str,
               record: dict) -> tuple[str, list[str]]:
    refused = registry_gate(pinned, presented)
    if refused:
        return "refused", refused
    return evaluate(registry, people, now, record)
