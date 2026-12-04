---
name: "pr-hygiene"
description: "Reconcile pull requests before opening one, when correcting a failed PR, after superseding one, and during session handoffs."
---

# PR Hygiene

Use authorized shared context (through your context provider where one is configured) to find the ticket and prior attempts. Confirm live PR state, head, base, checks, and review in the code host. Use the work tracker for authorization, scope, and decisions. Preserve the existing change route and human merge authority.

## Before opening or correcting a PR

Apply [Merge review and authorization](../../../00_UniversalStandards/08_Governance_Guardrails.md#merge-review-and-authorization). Record the lane and justification, exact PR head, affected work package, material dependencies, evidence maturity, and approval or blocker. Separate the implementer's assessment from independent evidence and reassess when the head or material dependencies change. A report-only PR has its own eligibility, independent of the risk and merge authority of the implementation it assesses.

Search the target repository for open and recently closed PRs by ticket, branch, and scope. Check the existing PR's diff and history. Default to updating the same PR when the branch can carry the correction. Diagnose failed checks and rerun the existing independent CI on the corrected head.

Replace a PR only when its existing branch cannot carry the authorized correction or a documented workflow requirement requires a fresh branch. Record why, link the original and replacement in both directions, and carry forward relevant review, CI evidence, and unresolved decisions. Resolve the obsolete PR under existing authorization. If closing it needs owner action, leave it open, mark it superseded in the handoff, and record the action needed.

## Resolve actionable CI failures

1. **Inspect.** Record the failed gate, exact revision, independent CI run or job, and the observed failure. Distinguish confirmed causes from hypotheses.
2. **Reconcile and journal.** Check the CAPA proof journal, findings register, and Jira before proposing work. Match by cause and affected control. Append material evidence for an existing finding to the [CAPA evidence history](../../../docs/CAPA_EVIDENCE.md), even when a Jira ticket already exists. Include the finding ID, observation date, PR, exact revision, independent CI link, and factual observation. Use existing CAPA intake for a distinct actionable finding. Reuse the responsible finding and ticket and verify their links. For an unchanged recurrence, cite the existing evidence and next action. Keep private evidence in its authorized location.
3. **Resolve.** Identify the responsible PR and ticket, the smallest justified correction, and who owns the next action. Prioritize critical-path blockers. Apply authorized fixes and preserve required gates and assertions. Record any blocked journal or correction step with its owner and required decision.
4. **Verify.** Require the existing independent CI on the corrected revision. Close findings only after the required verification on the default branch and reconcile the proof journal, register, and ticket.

Report each material blocker as **blocker → CAPA finding → Jira ticket → next action → verification status**.

## Reconcile in the existing handoff

| Status | Meaning |
| --- | --- |
| Active | Work or legitimate review is in progress. |
| Blocked | An external dependency prevents progress. Record the dependency and next action. |
| Superseded | A linked replacement carries the work. Record whether the original still needs closure. |
| Failed | The current attempt has failing checks. Record the failure and correction path. |
| Decision pending | The owner or reviewer must decide. Record the decision needed. |

Use the existing [Session Handoff](../session-handoff/SKILL.md) to record material state changes, evidence, and next actions. Age alone is insufficient to close a legitimate pending review or automated dependency upgrade.
