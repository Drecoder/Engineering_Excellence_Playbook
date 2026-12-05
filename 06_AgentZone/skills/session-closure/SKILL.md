---
name: session-closure
description: Close a Factory session by reconciling engineering deltas, obtaining required Owner decisions, and saving a verified handoff for the next Daily Scrum. Use on /session-closure, Owner-directed termination, or an authorized session boundary.
---

# Session Closure

Apply through [Skill Application](../skill-application/SKILL.md) at the approved environment pin. Use the opening Daily Scrum objectives, actual execution evidence, and approved local Shared Intelligence bindings. Stop starting engineering work when closure begins. Save meaningful discoveries even when they have no immediate action.

The initial human-operated hard stop is approximately 90% utilization, reserving approximately 10% for closure. Use a reliable authorized reading when available. Otherwise rely on explicit Owner invocation. Treat the reservation as a hypothesis and record observable closure usage, duration, retrieval overhead and record volume. Use subsequent retrieval evidence to assess rework and information loss.

## Sequence

1. **Fowler Technical Debt Quadrant.** Apply the [Engineering Intelligence procedure](../../../07_SoftwareFactory/03_Agentic_Scrum.md) to debt introduced, discovered, reduced or resolved since opening. Cite evidence and leave unsupported classifications open.
2. **Principal and Interest.** Apply the same canonical procedure to changes in remediation cost and recurring consequences. Separate actual from projected impact and retain uncertainty. Reconcile qualifying events through [CAPA Exception Handling](../capa-exception-handling/SKILL.md).
3. **Product Owner validation.** Invoke the [Product Owner Reasoning Drill](../product-owner-reasoning-drill/SKILL.md) for actual decisions. Evaluate outcomes against session objectives, acceptance criteria, delivered value and Sprint Goal. Separate accomplishments, deviations, blockers, discoveries and proposals. Ask required questions individually and wait for explicit answers. Preserve decisions and rationale. Leave MoSCoW and RICE to next Daily Scrum. If a required answer remains pending, preserve the closure checkpoint as pending and stop before the validated closing handoff.
4. **Factory Handoff.** Invoke [Session Handoff](../session-handoff/SKILL.md) after validation completes. Reuse its format and consolidate engineering and product intelligence, progress, lessons, debt, evidence, Owner decisions, CAPA, unresolved work and continuation points. Capture past evidence and superseded decisions, present verified state and active blockers, and future verification, dependencies and commitments. Keep hypotheses and proposed solutions distinct from verified outcomes.

## Persistence and continuation

The validated Factory Handoff is the sole completed Session Closure record. Use the existing Skill Application report-completion route and authorized local Shared Intelligence destination. When a required answer is pending, persist only an append-only checkpoint containing the accumulated evidence, recorded decisions and outstanding questions. An authorized session resumes from that checkpoint and cites it in the validated handoff after explicit completion. Preserve the checkpoint as historical evidence. Use stable factory, agent, date and activity identity, independently read back saved bytes and match SHA-256, and link the exact local path for each saved record. On access or verification failure, preserve evidence and apply [Blocker Disposition and Continuation](../blocker-disposition-and-continuation/SKILL.md), with CAPA where applicable. Routine artifacts use no Git or engineering CI.

At the next Daily Scrum, use existing context acquisition to retrieve the latest validated handoff and detect any newer unresolved closure checkpoint. Reconcile both against fresh evidence and carry forward pending questions without inferring approval. Track retrieval gaps and observable variance against standalone handoff evidence before claiming a benefit.
