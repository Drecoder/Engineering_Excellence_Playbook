"""
Reference evaluation for agent_identity.v1 (KAN-169): how one action record is judged against the
owner-approved registry. Any implementation (agent-pr, the orchestrator's admission) must agree with
evaluate() on the contract's vectors. A specification aid, not an enforcement point.

Outcomes:
  refused     the action breaks its authorization or its identity (expired, revoked, reassigned,
              unknown or inactive agent, signer or push principal not registered to the agent).
  unverified  nothing is broken, but the evidence cannot establish which agent acted. Unknown
              capabilities, a person's push credential, a product-wide signer and unverified
              signatures all land here. Unknown never becomes verified.
  verified    independent evidence ties the action to the agent and its current lease.

Never read: the commit email and the agent's own declarations. Pure: no clock, network or files.
"""

from datetime import datetime

CAPABILITIES = (
    "own_push_identity",
    "commit_signing",
    "signer_unique_to_agent",
    "verifiable_session_link",
    "short_lived_credentials",
)


def _time(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _matches(signer: dict, registered: dict) -> bool:
    if signer.get("type") != registered.get("type"):
        return False
    keys = [k for k in ("fingerprint", "github_account") if k in registered]
    return bool(keys) and all(signer.get(k) == registered[k] for k in keys)


def evaluate(registry: dict, people: set, now: str, record: dict) -> tuple[str, list[str]]:
    agent = registry.get(record["agent_id"])
    if agent is None:
        return "refused", ["unknown_agent"]
    if agent["status"] != "active":
        return "refused", ["agent_not_active"]

    auth, prov, execution = record["authorization"], record["provenance"], record["execution"]
    sig = prov["signature"]
    caps = agent["capabilities"]

    refused = []
    if _time(now) >= _time(auth["expires_at"]):
        refused.append("authorization_expired")
    if auth["revoked"]:
        refused.append("authorization_revoked")
    if auth["lease_holder"] != record["agent_id"]:
        refused.append("lease_reassigned")
    signer = None
    if sig["status"] == "verified":
        signer = next((s for s in agent["signers"] if _matches(sig["signer"], s)), None)
        if signer is None:
            refused.append("signer_mismatch")
    if prov["push_actor"] not in people and prov["push_actor"] not in agent["push_principals"]:
        refused.append("push_principal_mismatch")
    if refused:
        return "refused", refused

    unverified = []
    if prov["push_actor"] in people:
        unverified.append("push_as_person")
    if execution["authenticated_by"] in ("self_declared", "none"):
        unverified.append("execution_not_authenticated")
    if sig["status"] != "verified" or sig["verified_by"] == "none":
        unverified.append("signature_not_verified")
    elif signer["scope"] == "product":
        unverified.append("signer_not_unique_to_agent")
    for name in ("own_push_identity", "signer_unique_to_agent"):
        if caps[name] == "unknown":
            unverified.append(f"capability_unknown:{name}")
    if caps["verifiable_session_link"] != "supported":
        unverified.append("session_link_unverifiable")
    if unverified:
        return "unverified", unverified
    return "verified", []
