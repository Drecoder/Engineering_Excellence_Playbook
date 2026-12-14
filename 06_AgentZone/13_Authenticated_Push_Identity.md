# Authenticated Push Identity

*Who pushed is decided by an independent verifier, from evidence, against a pinned and
owner-approved registry. The writer only writes what the verifier has admitted.*

**Status: PROPOSED** (KAN-169 slice 3; design only). Nothing here is enforced. This document adds
no credential, workflow permission, infrastructure or runtime check, and changes no existing
contract: it uses `agent_identity.v1` (`schemas/agent_identity.v1.schema.json`), the registry
(`registry/agents.v1.json`) and the existing reference evaluator
(`tests/contracts/agent_identity_reference.py`) as they are. Its vectors are
`schemas/examples/agent_identity/push_vectors.v1.json`, checked by
`tests/contracts/test_push_identity.py`. It is part of the correction of F-0208, which stays open
until enforcement is shown with independent runtime evidence.

---

## 1️⃣ The Problem

Today an agent's push reaches GitHub on the owner's credential (push actor `Drecoder`), and the
`agent-pr` check decides "agent-authored" from a commit email the agent sets itself (F-0208). So
the Factory cannot tell, from evidence, which agent pushed, under which lease, or whether the
agent was allowed to push at all.

## 2️⃣ Two Roles, Kept Apart

| Role | Decides | Holds | Never |
| :--- | :--- | :--- | :--- |
| **Identity verifier** | Whether one push is `verified`, `unverified` or `refused`, from the action record and the pinned registry | Read access to evidence: the registry revision, the orchestrator's lease state, the execution identity's proof, the signature check | Holds a write credential, writes to a repository, or issues a lease |
| **Factory writer** | Nothing about identity | The existing Factory GitHub App (`ddi-factory[bot]`); the per-lease credential that KAN-56 designs | Writes without a `verified` decision for that exact commit and lease; vouches for its own pushes |

The verifier is not the writer, and neither is `agent-pr`: whether `agent-pr` later hosts the
verifier, the writer, or neither is an open decision (§6). The orchestrator stays the only owner of
session, lease, revocation and fencing state; the verifier reads it and never keeps a second copy.
There is one identity registry, in this playbook.

## 3️⃣ One Push, Judged in Order

1. **Registry gate.** The verifier holds one pinned revision of `registry/agents.v1.json`: the EEP
   commit it came from and the file's SHA-256. If the registry it is given is missing, from
   another commit, or has a different digest, it refuses (`registry_unavailable`,
   `registry_revision_stale`, `registry_digest_mismatch`) and evaluates nothing. Only a reviewed,
   owner-approved change moves the pin. The `approved_by` field is a description, not proof of
   approval: the proof is the reviewed merge that produced the pinned commit.
2. **Evaluation.** Past the gate, the outcome is exactly `evaluate()` from the existing reference
   evaluator. No rule is added or changed.
3. **Write.** Only a `verified` push is written. `unverified` and `refused` are both refusals to
   write: unknown never becomes verified.

## 4️⃣ Fail Closed

| Condition | Outcome | Reason |
| :--- | :--- | :--- |
| No registry, or the verifier cannot read it | refused | `registry_unavailable` |
| Registry from another commit than the pin | refused | `registry_revision_stale` |
| Pinned commit, different digest | refused | `registry_digest_mismatch` |
| Agent not in the registry, or not active | refused | `unknown_agent`, `agent_not_active` |
| Now is at or past the lease's `expires_at` (stale writer) | refused | `authorization_expired` |
| Lease revoked early | refused | `authorization_revoked` |
| Lease now held by another agent | refused | `lease_reassigned` |
| Verified signature from a key not registered to the agent | refused | `signer_mismatch` |
| Push actor neither a person nor a registered principal of the agent | refused | `push_principal_mismatch` |
| Pushed on a person's credential | unverified | `push_as_person` |
| Execution identity only declared, or missing | unverified | `execution_not_authenticated` |
| Signature absent, or checked by no one | unverified | `signature_not_verified` |
| Signer shared by every user of a product, or by every agent behind the shared writer | unverified | `signer_not_unique_to_agent` |
| A needed capability is still `unknown` | unverified | `capability_unknown:*`, `session_link_unverifiable` |

The commit email and anything the agent declares about itself are never read. A GitHub
`Verified` badge only says a key signed the commit, not which agent used the key.

## 5️⃣ What the Vectors Show

The vectors judge each push against either today's registry or an illustrative target registry.
The target registry describes what would have to be true after evidence and owner review. It is
not evidence, and nothing in it is approved.

- **Today, nothing is verified.** Claude Code pushes on the owner's credential with one
  product-wide signer, so it is unverified. Codex is unsigned and every capability is unknown, so
  it is unverified. A Copilot bot push, or a Claude Code push through the Factory writer, is
  refused, because the registry names no push principal for either: registration grants no write
  authority.
- **The shared writer cannot attribute by itself.** One Factory App writes for every agent, so a
  push signed only by the App stays unverified (`signer_not_unique_to_agent`). In the target, the
  agent is attributed by evidence unique to it: an execution identity that the platform
  authenticates, and a signer scoped to that agent. Agent attribution stays separate from the
  App's identity.
- **Target cases that verify:** Claude Code and a custom Factory Builder through the Factory
  writer, and Copilot through its own bot identity. Each needs its capabilities established by
  evidence first.
- **Codex stays fail-closed.** Even in the target, Codex is all unknown with no signer or push
  principal, so a push through the writer is refused. Proposals by other routes stay open to it.
- **KAN-56 proofs:** expiry (a stale writer at `expires_at`), early revocation, and reassignment
  are refused. Competing-session exclusion is not shown yet (§6).

## 6️⃣ Open Decisions for the Owner

1. **Pin mechanism.** Which existing trusted mechanism carries the approved revision. One
   proposal: a full commit SHA and digest pinned in the verifier's configuration and moved only
   by a reviewed pull request, the way callers pin the central gates. The registry is not vendored.
2. **Where the verifier runs.** As a step in an existing workflow (not necessarily `agent-pr`),
   or in the orchestrator's admission. It needs no write permission in either place.
3. **Execution identity per provider.** Which proof each agent can present: OIDC workload, a
   provider session the Factory can check, or none. Today none is established. An `unsupported`
   value describes the present integration, not a permanent limit of the provider.
4. **Agent-scoped signer.** Whether the writer signs per agent (for example, a per-agent key held
   in KMS) or attribution rests on the execution proof alone. The reference evaluator needs an
   agent-scoped signer, so the second choice would be a contract change (`.v2`).
5. **Competing sessions.** The reference evaluator does not compare the execution session with the
   lease's session. KAN-56 decides whether that becomes a new refusal, through a reviewed change
   with its own vectors.

## 7️⃣ Not in This Slice

No runtime enforcement, credential, App permission, workflow permission, infrastructure or
deployment. F-0208 stays open, and OSS Lab PR #33 stays read-only, until enforcement is shown with
independent runtime evidence. Merges stay with people.
