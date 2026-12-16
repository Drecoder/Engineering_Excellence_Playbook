---
name: work-scope-confirmation
description: Confirm implementation scope once with the Owner before modifying a Factory or sub-factory component, and carry the confirmed scope across agent handoffs.
---

# Work Scope Confirmation

Apply before implementation in the parent Factory and every sub-factory. Retrieve the relevant Shared Intelligence through the approved provider and reconcile the latest attributable Owner decision. If retrieval is incomplete, verify the applicable decision through the authorized source or surface the gap.

Use [5W1H](../../../07_SoftwareFactory/03_Agentic_Scrum.md#5w1h) to frame significant new scope in the existing confirmation record. Reuse applicable confirmed answers.

For a new implementation scope, present these fields together:

- **Project** — the Factory or sub-factory workstream.
- **Repository** — the repository to modify.
- **Component** — the existing workflow, service, or component to modify.
- **Objective** — the specific expected outcome.
- **Execution** — how the capability will run and who triggers it.
- **Reporting** — where evidence and results will be recorded.
- **Architecture** — existing system boundaries and approved controls to preserve.
- **Out of scope** — changes and additions excluded from this work.

Ask the Owner to confirm or correct the scope once. Implementation may begin when the Owner's explicit confirmation is attributable and recorded. An existing confirmation covering the same work, including an explicit confirmation in the current conversation, satisfies this gate. Silence and elapsed time do not constitute confirmation.

Append the confirmed fields, date, Owner decision source, work reference and predecessor to the approved Shared Intelligence record. Verify retrieval and integrity through the existing procedure. A successor agent inherits the confirmed scope. Reconcile material changes through the Owner before implementing them and append the superseding decision.

Proceed autonomously through authorized implementation decisions and independent verification. Preserve existing architecture and governance. Additional repositories, workflows, registries, components or permissions require an explicit scope change. Escalate genuine blockers through the existing route. Scope confirmation leaves independent CI, IAM, publication, merge and contribution approvals in force.

## Small diffs and architectural integrity

Apply to every candidate patch, specification change and CI gate update within the confirmed scope.

- **Scope.** Change only what the target issue or gate requirement needs. Make no unrequested refactor, new abstraction, retry, fallback or dependency change. Keep a structural change in its own change, apart from behavior.
- **Boundaries.** Preserve existing system boundaries, ownership splits, contracts and failure semantics, such as a rejection code (for example `invalid_scope`), message deletion or acknowledgment settings (for example `delete_message_on_reception=False`), per-batch limits, timeouts and visibility-timeout behavior. Changing one of them is a scope change.
- **Risks.** Name boundary and edge-case risks in the change record instead of resolving them silently: path filters that miss root-level build or wrapper files, non-standard test layouts, timing and visibility windows, and a patch whose SHA-256 or file count differs from its registered manifest. An unresolved risk that affects correctness holds the change.
