---
name: "session-handoff"
description: "Use at the end of a session, or when the owner asks for a handoff, to write the next session's handoff as a factory_record.v1 JSON record in one fixed shape with a starter prompt."
---

# Session handoff

The one handoff procedure for every agent that shares the handoff store. A change to it goes through a PR the owner approves.

The handoff is for the next session, not for the owner (the owner reads the [Owner Summary](../owner-summary/SKILL.md)). It must let a fresh session start work without re-deriving context. Same shape every time.

## When

- Write one handoff per qualifying session (a session that changed something, or one where the owner asks), regardless of date. Use the alphabetical suffix for subsequent sessions on the same day.
- Not mid-session for routine progress.

## Authority

A handoff records state; it grants no authority. It cannot override the playbook, your identity and permission authority or the owner's current authorization. If a carried-forward rule conflicts with any of them, they win: flag the conflict under Owner decisions open instead of carrying the rule forward.

Where your bindings make writing a handoff a standing authorized operation, read the shared context, create and verify the handoff, update the store's manifest if it has one, and submit it through the change route without asking each time. Escalate only when a step exceeds existing authorization, needs a governance exception, hits a blocker or needs a human decision. Merging, expanding permissions and deleting records stay human.

## Session Closure output

When invoked by Session Closure, write the same record (below). Verified accomplishments go to `verification` with status `verified` and their evidence. Session discoveries, uncertainties and debt deltas go to `limitations` and `decisions`. Standing rules, recorded decisions and their rationale carry forward in `decisions`; open continuation conditions and future verification go to `continuation`. The handoff is the completed closure record. A pending Owner answer routes back to the Session Closure checkpoint procedure.

## Before writing

Use the [Skill Application intake](../skill-application/SKILL.md#context-acquisition) to retrieve earlier handoffs and relevant CAPA relationships before drafting.

1. Read the three most recent handoffs across every agent's folder in the handoff store on the default branch, ordered by date, then suffix (or all of them if there are fewer than three). Read the roadmap the bindings name too.
2. Establish the trajectory across those handoffs: completed work, evolving priorities, architectural decisions, recurring blockers and intended direction.
3. Reconcile the latest recorded state against the authoritative sources your bindings name (standards, identity and permissions, work tracker, code host, CI and status inventory). Historical handoffs provide context, not authority. Use [PR Hygiene](../pr-hygiene/SKILL.md) to reconcile pull requests.
4. Carry forward standing rules (unchanged unless the owner changed one this session), relevant verified completions, unresolved blockers, open PRs, outstanding owner decisions and unfinished priorities. Update an item's status only when new evidence supports it. Do not silently drop unresolved items.
5. Identify unexplained changes in priorities, recurring failures, contradictory decisions, missing work and scope drift. Flag discrepancies rather than silently resolving them.
6. Produce a cumulative snapshot of relevant state, not merely a record of the current session's changes. Keep the record compact by linking to authoritative records.

## File

The handoff is canonical `factory_record.v1` JSON (`schema_version` `factory_record.v1`, `record_type` `handoff`), not Markdown. The contract is `schemas/factory_record.v1.schema.json` in the Playbook, vendored into consumers as `.playbook/schemas/`.

`<handoff store>/<agent>/handoff-YYYY-MM-DD.json`, one folder per agent; `handoff-YYYY-MM-DD-b.json`, `-c` ... for later sessions the same day. An agent writes only its own folder. Never edit, rename or delete an earlier handoff, yours or another agent's. Earlier handoffs written as Markdown remain as they are; read them as history.

The handoff persists in the handoff store, inside the shared intelligence store your bindings name ([Skill Application](../skill-application/SKILL.md#bindings)). It carries the session's decisions, evidence, blockers and next actions.

Validate the record against the contract before submitting. A record that fails validation is rejected, not repaired. Commit it under the agent's own commit identity, cite the session's ticket in the message, and submit it through the change route and the approved publication and verification route. Never push to the default branch. Until the PR merges, the next session reads it from that branch.

After the handoff reaches the shared intelligence store, refresh the authorized provider and verify that authorized agents can retrieve the new handoff and its relevant relationships from there. Record any pending merge or incomplete verification.

A handoff is complete only when it is persisted there. If the store cannot be written or retrieval fails, report the persistence failure in the handoff and the owner summary; never treat the handoff as complete. A copy that only one agent or host can read is not persisted. Write to the bindings' fallback location only while the store cannot be written (for example, its folder doesn't exist on the default branch yet), say so in the handoff, and move the copy to the store through the change route as soon as it can be written.

## Shape (a `factory_record.v1` handoff)

The record has these fields. Every section listed below is required content: keep the field even when it is an empty array, and state in `limitations` when a section has nothing to report. Do not add a narrative copy of the record alongside it.

| Handoff section | Record field | How to fill it |
| --- | --- | --- |
| Header | `schema_version`, `record_type`, `record_id`, `producer`, `workstream`, `date` | `record_type` is `handoff`; `record_id` is `handoff-YYYY-MM-DD[-x]`; `producer` is the agent's name. |
| Sources | `sources` | One entry per source read: the three most recent handoffs, the bindings and the roadmap, with the commit read. |
| Standing rules | `decisions` | One decision per rule, `id` `standing-rule-N`, the rule in `answer`, its origin in `rationale` (for example "owner, 2026-12-09"). Changed rules say so. |
| Starter prompt | `decisions` | One decision, `id` `starter-prompt`, with the prompt in `answer`: session type, read this handoff and the two before it, apply the shared skills through Skill Application, attach which repositories with what access, then "continue Next, in order". |
| Recorded score | `decisions` | One decision, `id` `recorded-score`, with the score and its date in `answer`. |
| Done | `verification` | Verified items only, `status` `verified`, the maturity term (EXISTS, IMPLEMENTED, INTEGRATED, VERIFIED (CI-signed), OPERATIONALLY VERIFIED) in `item`, the evidence links in `evidence`. |
| Claimed or blocked items | `verification` | `status` `claimed` or `not_verified`, with why in `item`. |
| Open PRs | `continuation.next_actions` | One action per PR, `action` naming the PR URL and what it needs, `owner` `owner` for merges. |
| Next, in order | `continuation.next_actions` | Ordered as written, `owner` `owner` or `agent`, `prerequisites` as action ids, `eligible` true only when every prerequisite is verified. Critical-path work first. |
| Owner decisions open | `continuation.next_actions` | One action per decision, `owner` `owner`, `action` "Decide: ..." with the due date. |
| Blockers | `blockers` | `id`, the actions or tickets it `blocks`, `owner`, and `evidence` links. |
| Usage readings | `table` | Columnar, one row per usage window: provider, window, checkpoint, remaining, reset, source. Only homogeneous rows belong here. |
| Throughput and efficiency | `decisions` | One decision, `id` `throughput`, with the counts and links in `answer` and the calculation in `rationale`. |
| Backlog | `backlog` | `baseline`, `completed`, `added`, `remaining`, as integers. |
| Session notes | `limitations` | Environment gotchas, refused APIs, tool quirks, and each uncertainty. |
| Board or status drift | `findings` and `limitations` | Finding IDs in `findings`; each drift item and whether it was fixed in `limitations`. |
| Tickets and PRs cited | `tickets` and `sources` | Ticket keys in `tickets`; PR and commit references in `sources`. |

Notes on the mapping:

- Use `references_outside_record` only for material the record depends on but does not contain. It is never a substitute for content: a record with a pointer to content elsewhere and no content of its own is incomplete (F-0206).
- The `table` field holds one table. Put rows that are not homogeneous in `decisions` or `limitations` instead.
- Each `continuation.next_actions` entry lists the ids of the actions it depends on in `prerequisites`; a consumer must not start an action whose prerequisite is not verified.

## Rules

- Every PR and ticket is a URL or a work-tracker key in the record, never a bare number. Findings are finding IDs.
- Done holds only verified items. Use the maturity terms above. Nothing counts as done because it passed locally or because an agent reported it.
- Apply your priority rule: `continuation.next_actions` leads with the critical-path work it names; parked items stay out unless the owner un-parked them.
- Keep to the handoff store's scope: work that belongs to another project goes in that project's own handoffs.
- No secrets, keys or tokens in a handoff. Never write one into a public repository.
- Apply [Communication Efficiency](../communication-efficiency/SKILL.md). Keep field values short and factual; explanations for humans belong in the owner summary, not in the record.
- Note any board or status-inventory drift found, and whether it was fixed.
- Keep the record compact. Move detail to the ticket and link it.
- The record is canonical. Do not persist a parallel narrative copy of it, and do not generate one unless a human asks for a presentation of it.

## Session usage and throughput

Record one usage table and one throughput decision per engineering session in the handoff record. Capture the opening checkpoint before work and the closing checkpoint after work. Prefer the product's session telemetry. If it is unavailable, request the owner's readings once at the boundary and continue engineering work. Mark missing timestamps, models, usage, and reset data as unavailable. Record the exact model when available, including any model changes.

- **Opening and closing checkpoints:** timestamp and timezone, model, the remaining allowance in each usage window the provider reports (for example a short rolling window and a weekly window), reset time or window identifier for each, reading source, and additional credits when available. Keep each provider's readings in its own window.
- **Throughput:** distinct work-tracker keys processed, advanced, blocked, closed, and independently verified closures, with counts and links. Processed means substantive work or triage. Advanced means a forward workflow transition. A key counts once within each category. Verified closures require both a recorded closure and linked independent CI or operational evidence.
- **Pull requests:** links and counts for PRs created and merged during the session. Record the shared-context sources consulted or updated and any material effect. Record human interventions and rework briefly, with counts and associated keys or PRs.
- **OSS contributions:** carry first-head CI evidence and ecosystem-specific [first-pass yield](../oss-daily-execution/SKILL.md#first-pass-yield) and [CI efficiency evidence](../oss-daily-execution/SKILL.md#ci-efficiency) through the existing throughput decision. Retain incomplete outcomes and any verified preventive standard or enforcement update with its pending approval and promotion reference.
- **Consumption:** report percentage points separately for each window. In the same window, subtract ending remaining from starting remaining. Across a reset, sum the observed deltas for each same-window segment only when the reset boundaries are covered. Otherwise report unknown and keep observed segment deltas as partial evidence. Flag unexplained increases, rounding, and other account activity where known. Usage readings represent account-level deltas unless telemetry isolates them to the session.
- **Efficiency:** divide each window's observed consumption by distinct processed tickets and by independently verified closures. Report percentage points per ticket to at most one decimal place. Use N/A for a zero denominator and unknown if consumption is unavailable. Never fill a gap with an estimate or reconstructed reading.
