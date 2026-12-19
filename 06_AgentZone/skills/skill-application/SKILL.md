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
| During applicable event-driven verification | [Resource Efficiency and Lifecycle Verification](../resource-efficiency-verification/SKILL.md). Routine CI telemetry is deterministic, with agent investigation on evidenced anomalies. |
| Before implementation in the parent Factory or any sub-factory | [Work Scope Confirmation](../work-scope-confirmation/SKILL.md) |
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
| Shared intelligence store | The one persistent store, with its approved publication and verification route, that every authorized agent and scheduled process can read in any execution environment. Handoffs and session records persist there; a location only one agent or host can read does not qualify |
| Handoff store | Where handoffs live inside the shared intelligence store: per-agent folders, any manifest, the fallback location |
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
5. **Apply:** keep the selected skills active through reasoning, planning, execution, verification and reporting. Before stakeholder candidate implementation or verification, resolve the applicable approved stakeholder extension through the existing environment bindings, record its revision and apply its required checks. Refresh it when the approved revision changes. Pending amendments carry their review and promotion status until effective.
6. **Reassess:** when the task or its context changes (a new PR, a failed check, a material blocker or readiness change, a handoff, new shared context, a document to reconcile), repeat steps 1 and 2. At a governed operational failure or near miss, invoke [CAPA Exception Handling](../capa-exception-handling/SKILL.md) at the failure boundary before retrying or proceeding. Load it on demand and reuse reconciled context. Its invocation leaves existing write and remediation authority in place. When a qualifying blocker prevents authorized progress, select Blocker Disposition and Continuation at that execution stage. During Daily Scrum reconciliation, select it for qualifying unresolved blockers or missing dispositions within the report's authority.
7. **Validate:** check adherence before delivery. An agent's self-check is a claim, not independent evidence. Existing CI gates and the owner-controlled merge stay mandatory. Review by another agent is advisory by default. It blocks only when existing authoritative governance explicitly requires it, or when an unresolved material discrepancy prevents approval. Existing requirements for shared contracts, protected changes and risk escalation are unchanged. Unless a cross-agent review is mandatory, describe a PR as "ready for owner review after required checks", and share review findings through the handoff and the findings record.
8. **Feedback:** preserve material findings through the existing shared context (the handoff store, and the findings record for findings), and route a material deviation through your existing corrective-action procedure.

An evidenced stakeholder candidate or contribution-process failure invokes CAPA Exception Handling's [failure-driven stakeholder standards maintenance](../capa-exception-handling/SKILL.md#failure-driven-stakeholder-standards-maintenance) through the existing PR Hygiene failure outcome. Use the same evidence identity and disposition reference in executable workflow consumers. Keep the existing verification, publication, promotion and Owner approval boundaries. Autonomous detection and preparation confer no authority to publish or promote a standard.

## Merge assessment

Use [Merge review and authorization](../../../00_UniversalStandards/08_Governance_Guardrails.md#merge-review-and-authorization) through PR Hygiene. Explicitly invoke the pinned [upstream Blast Radius skill](../blast-radius/SKILL.md) for behavioral, contract, infrastructure, IAM, security boundary, executable instruction, governance behavior, and mixed changes. For dependency changes, invoke it when compatibility and executable evidence leave material safety assumptions unresolved. Use deterministic scope checks for eligible report-only and ordinary non-behavioral changes. Record the invocation decision and evidence. Preserve upstream frontmatter and output. If companion capabilities are unavailable or unapproved, record the gap and preserve human review.

Apply the canonical [5W1H planning framework](../../../07_SoftwareFactory/03_Agentic_Scrum.md#5w1h) at Sprint initiation or significant scope changes. Apply [prompt and harness evaluation](../../../07_SoftwareFactory/03_Agentic_Scrum.md#prompt-and-harness-evaluation) through the existing Daily Scrum and affected-change evaluation. Reuse confirmed scope and prior evidence.

## Session Closure

Select [Session Closure](../session-closure/SKILL.md) at the approved environment pin for an explicit `/session-closure`, an Owner-directed end, or an authorized session boundary. A pending required Owner answer leaves the checkpoint pending and blocks the validated closing handoff.

In environments whose bindings authorize direct local Shared Intelligence, the report-completion operation saves informational outputs there and verifies independent read-back before claiming persistence. Preserve record identity and prior records. A missing destination or failed write stays pending through the existing blocker route. Use no Git fallback for these reports. Governance, engineering changes and register updates keep their existing approval routes.

## Operational report publication

When a skill finishes an operational report or a completed report stage, use its authorized report-completion route. The Git procedure below applies only where the environment explicitly authorizes Git publication for that record. The environment bindings supply the approved reporting identity, destination repository and branch, permitted paths, record identity, and publication authority. A skill that only reports in chat or prepares evidence inherits that scope. Missing or conflicting authorization leaves the report pending.

1. Validate identity, destination, exact revision, and the complete diff against the approved scope. A reporting-only exception accepts only new records under the approved paths. Corrections and interrupted sessions append or resume under the destination's existing identity policy.
2. Use the existing governed PR route and independent CI. Preserve human review and merge where required. Where the Owner has approved and activated a reporting-only exception, merge only the exact validated head after all required checks pass and repository protections allow it. An updated head needs fresh validation. Mixed changes and unverified checks remain pending.
3. Read the records back from the destination branch and verify their content and provenance. Record the submitted SHA, CI run, PR, and destination commit. A merge records persistence. Independently verified claims, Owner decisions, and authority to execute each require their own evidence.
4. If publication fails, preserve completed work in the authorized location and report the specific blocker. Invoke CAPA Exception Handling for a qualifying failure. Keep pending decisions and incomplete stages available to the next session. Use the same identity on retry to prevent duplicate records or PRs.

Report-producing skills define their report content and call this procedure through Skill Application. Environment-specific schedules, connectors, destinations and rollout rules stay in the bindings.

### CAPA report eligibility

Reuse CAPA Exception Handling, authorized intake and existing projections. Before publication, reconcile the owning finding, affected control, component and fingerprint against the register, journal, evidence and work tracker. Reuse the existing finding for matching evidence and carry incomplete deduplication as pending. Never invent an ID, duplicate an intake, or publish private evidence to a public destination.

After an environment explicitly enables CAPA report publication, eligible projections may record new findings, append supporting evidence and root-cause analysis, and record proposed corrective and preventive actions. Cite source revisions and independent evidence where available. Mark hypotheses and proposals as such. Use the existing append-only journal and evidence rules and the approved register projection contract. A new register entry is eligible only as the authorized projection of intake. Updates to status, risk acceptance, closure, deadlines or execution authority stay on the human approval route. A merge records the CAPA report and grants no authority to execute its proposals. Code, policy, permissions and governance changes retain normal approval.

### Blast Radius report eligibility

Register the pinned upstream Blast Radius skill as a report producer. Preserve its report body and headings unchanged. Record the assessed repository, PR link, full submitted SHA and supporting verification links in the publication PR or authorized record metadata outside the upstream report body. Preserve the evidence maturity and unresolved assumptions as reported. If the assessed head changes, keep the prior report as historical evidence and append a new assessment where required.

Publish through the existing shared operation only when the environment bindings authorize the destination and a deterministic Green Lane control covers the report path. A report can be eligible for automatic persistence even when it records significant risks or unproven assumptions. Its report-only PR does not invoke Blast Radius. A mixed PR follows the behavioral change's assessment route. The report merge evidences persistence only. The assessed PR keeps its own review lane, independent verification, and merge authorization.

Validate the first approved reporting destination before enabling another. Each destination requires its own authorized identity, path and evidence checks.

## Content evaluation at report completion

When an operational report or meaningful stage completes, invoke the approved [Article and Carousel Creation](../article-and-carousel-creation/SKILL.md) skill to evaluate it. Load it at the environment pin and use the report and artifact permissions already in force. Run this after the report is available and independently of publication. Use the same hook for existing and future report producers. Skip generated content artifacts to prevent recursion. Unavailable pins, unsuitable subjects or content failures leave engineering, CAPA, handoff and publication results intact. Record skips or material blockers through the existing authorized route.

## Context Acquisition

1. If the environment authorizes a provider, start with one bounded retrieval for the task, ticket, incident, component or handoff. Discover relevant relationships and source revisions without requiring known finding IDs. Retrieve only context that bears on the task.
2. Assess coverage and provenance claim by claim. Reuse a complete claim with valid authoritative provenance at the revision the task requires. Refresh the context only when relevant revisions change or a new question requires more evidence.
3. Read the authoritative record directly when freshness, independent verification or missing evidence requires it. Follow the supplied source reference when available and record the reason for the additional lookup. Preserve the existing evidence requirements for material decisions and verification claims.
4. If the authorized provider fails or returns empty, truncated or incomplete results, disclose the limitation and reconcile the uncovered claims directly. A partial result is inconclusive about whether other records exist. If the environment authorizes no provider, use its documented direct-source path as normal. Report retrieval only when it was executed.

Use the existing workflow procedures for their specific evidence needs and any verification after publication.

## Known limitation

Loading is manual: an agent reads the skills because its starter prompt says to. This set does not claim automatic loading; that depends on your harness.
