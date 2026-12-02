---
name: capa-exception-handling
description: Handle qualifying operational failures and near misses in governed workflows, including failed verification, evidence preservation, publication, or read-back.
---

# CAPA Exception Handling

Apply at the failure boundary without waiting for an Owner prompt. Use the [Observability Rules](../../../AGENTS.md#observability-rules), [CAPA register rubric](../../../docs/POC_JOURNAL.md#the-capa-register-risk-deadlines-and-closure), [intake contract](../../../.github/ISSUE_TEMPLATE/capa.yml), and environment bindings. This procedure grants no new authority.

1. Preserve the original error and affected records, timestamps, context, exact revisions and impact. Record failures and near misses under the existing incident-record rule. If the normal store fails, use an authorized alternative and verify read-back before claiming persistence. If neither works, surface the evidence and the preservation gap through the authorized reporting channel.
2. Decide separately whether formal finding intake applies. Assess the violated rule, material impact, recurrence and control outcome. A transient error alone does not establish a finding. Separate observations, verified facts, hypotheses, independently established cause and unknowns.
3. Reuse authorized context from Skill Application. Reconcile the register, CAPA issues, journal, Jira and applicable Shared Intelligence by affected control, component and fingerprint. Identify an unresolved match, closed recurrence or regression, or a new finding. Treat incomplete reconciliation as pending and avoid duplicate registration.
4. Apply the existing category, severity rubric and deadline. Use the existing intake and projection route only if scope, access, publication boundary and required approvals permit it. Update an unresolved match through that route. For a verified recurrence, use the existing recurrence linkage. Otherwise preserve the decision-ready intake, name the authorized actor or unresolved ownership, and report what is pending. Never invent IDs or evidence.
5. Separate containment, correction, root-cause remediation and recurrence prevention. Give each proposed action measurable acceptance evidence. Use existing prioritization and debt frameworks when useful. Execution requires its own authorization.
6. Carry open findings and pending intake into the next reconciliation, handoff and prioritization. Successful later execution may establish restoration at that revision. Require independent evidence for recovery and closure, including evidence that applicable corrective and preventive actions work.

Use a single exception boundary per failed operation. If preservation, reconciliation or intake fails, retain what is available, report the secondary failure, and stop the failing path. Follow established retry limits and notify again on material change or a required escalation. In executable consumers, invoke the procedure from their failure outcome and keep the successful path free of CAPA-specific reads. Prompt-driven selection is an invocation rule. Runtime evidence is needed to show that a consumer actually followed it.
