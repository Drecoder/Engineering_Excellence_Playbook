---
name: "skill-application"
description: "Apply at the start of every task: how an agent selects, loads, composes and applies the skills in this set, and reassesses them as the task changes."
---

# Skill Application

The one procedure for using the playbook's shared agent skills. It adds no authority: the playbook's standards, your identity and permission authority and the owner's current authorization govern, as every skill states.

## Skills

| Applies | Skill |
| --- | --- |
| Every task, throughout | [Prevent Drift](../prevent-drift/SKILL.md), [Communication Efficiency](../communication-efficiency/SKILL.md) |
| When active work cannot proceed or reaches an approved execution limit | [Blocker Disposition and Continuation](../blocker-disposition-and-continuation/SKILL.md) |
| When its description matches the task | [Session Handoff](../session-handoff/SKILL.md), [PR Hygiene](../pr-hygiene/SKILL.md), [Documentation Reconciliation](../documentation-reconciliation/SKILL.md), [Owner Summary](../owner-summary/SKILL.md), [Product Owner Reasoning Drill](../product-owner-reasoning-drill/SKILL.md), [OSS Contribution Discovery](../oss-contribution-discovery/SKILL.md) |

## Bindings

The skills stay environment-neutral. One private bindings document per environment fills these slots and names the playbook commit SHA its skills are read at:

| Slot | What it names |
| --- | --- |
| Identity and permission authority | Who grants and enforces agent access |
| Work tracker | Where tickets and finding IDs live |
| Change route | How agent changes land: branch, bot identity, human merge |
| Findings record | The corrective-action register |
| Handoff store | Where handoffs live, per-agent folders, any manifest, the fallback location |
| Standing authorized operations | What agents do without asking each time |
| Context provider (optional) | Where shared context is hydrated from |
| Status inventory (optional) | A reference map of work |
| Priority rule (optional) | What leads "Next" and which scope stays out |

A binding may add environment-specific requirements; it never weakens a skill. The playbook's standards prevail over both.

## Procedure

1. **Intake:** identify the objective, scope, constraints and subject from the prompt. Resolve the authorized context provider through the environment bindings and follow [Context Acquisition](#context-acquisition) before other task-specific retrieval, analysis or execution.
2. **Select:** the always-on skills plus each conditional skill whose description matches.
3. **Load:** read the selected skills at the version your bindings pin, never from an unpinned, local or synced copy. Then read your bindings.
4. **Compose:** apply every selected skill. Skills hold no rank among themselves. When two conflict and neither text settles it, escalate through the existing route (Owner Summary's Decision needed, or Session Handoff's Owner decisions open); don't resolve it yourself.
5. **Apply:** keep the selected skills active through reasoning, planning, execution, verification and reporting.
6. **Reassess:** when the task or its context changes (a new PR, a failed check, a material blocker or readiness change, a handoff, new shared context, a document to reconcile), repeat steps 1 and 2. At a governed operational failure or near miss, invoke [CAPA Exception Handling](../capa-exception-handling/SKILL.md) at the failure boundary before retrying or proceeding. Load it on demand and reuse reconciled context. Its invocation leaves existing write and remediation authority in place. When a qualifying blocker prevents authorized progress, select Blocker Disposition and Continuation at that execution stage. During Daily Scrum reconciliation, select it for qualifying unresolved blockers or missing dispositions within the report's authority.
7. **Validate:** check adherence before delivery. An agent's self-check is a claim, not independent evidence. Existing CI gates and the owner-controlled merge stay mandatory. Review by another agent is advisory by default. It blocks only when existing authoritative governance explicitly requires it, or when an unresolved material discrepancy prevents approval. Existing requirements for shared contracts, protected changes and risk escalation are unchanged. Unless a cross-agent review is mandatory, describe a PR as "ready for owner review after required checks", and share review findings through the handoff and the findings record.
8. **Feedback:** preserve material findings through the existing shared context (the handoff store, and the findings record for findings), and route a material deviation through your existing corrective-action procedure.

## Context Acquisition

1. If the environment authorizes a provider, start with one bounded retrieval for the task, ticket, incident, component or handoff. Discover relevant relationships and source revisions without requiring known finding IDs. Retrieve only context that bears on the task.
2. Assess coverage and provenance claim by claim. Reuse a complete claim with valid authoritative provenance at the revision the task requires. Refresh the context only when relevant revisions change or a new question requires more evidence.
3. Read the authoritative record directly when freshness, independent verification or missing evidence requires it. Follow the supplied source reference when available and record the reason for the additional lookup. Preserve the existing evidence requirements for material decisions and verification claims.
4. If the authorized provider fails or returns empty, truncated or incomplete results, disclose the limitation and reconcile the uncovered claims directly. A partial result is inconclusive about whether other records exist. If the environment authorizes no provider, use its documented direct-source path as normal. Report retrieval only when it was executed.

Use the existing workflow procedures for their specific evidence needs and any verification after publication.

## Known limitation

Loading is manual: an agent reads the skills because its starter prompt says to. This set does not claim automatic loading; that depends on your harness.
