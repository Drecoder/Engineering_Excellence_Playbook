# Agentic Scrum: How the Owner and the Agents Run the Work

*Status: adopted 2026-11-25; the first formal Sprint is December 2026. Each capability below is marked
implemented or proposed, and nothing proposed counts until it is merged and verified.*

The factory has one person, who is its stakeholder, Product Owner and approver, and two AI agents
that do the engineering work (Claude and Codex). Agentic Scrum is how that work is planned,
inspected and improved each month. It is **Scrum-informed, not Scrum-compliant**: it keeps Scrum's
empiricism (transparency, inspection, adaptation) and its events, and it says plainly where it
differs from the Scrum Guide (§5).

---

## 1️⃣ Accountabilities

| Who | Holds |
| :--- | :--- |
| **The owner** | The Product Goal and every Sprint Goal; the backlog's order; every merge and every approval; Scrum Master accountability |
| **The agents** | Execution: they build, verify, report and record. They make claims; CI makes evidence (`AGENTS.md`, Agent Rules) |

Agents never approve, merge, deploy or change their evaluator. They work in staging (QA) or prod
and change things only through DEV (`01_Software_Factory.md` §5).

---

## 2️⃣ Artifacts

| Scrum artifact | In the factory |
| :--- | :--- |
| **Product Goal** | The MVP and its gates in the factory roadmap |
| **Product Backlog** | The board: one workflow for development work and CAPA findings (`01_Software_Factory.md` §3) |
| **Sprint Goal** | Set and approved by the owner at Planning, with pass/fail acceptance criteria; a weighted score is reported but never offsets a failed mandatory criterion |
| **Sprint Backlog** | The ticket keys listed in the Sprint's planning record |
| **Increment and Definition of Done** | Done means merged and verified on the default branch, with evidence maturity from EXISTS to OPERATIONALLY VERIFIED |

---

## 3️⃣ Events

| Event | When | Who | Record |
| :--- | :--- | :--- | :--- |
| **Sprint** | One calendar month | Everyone | The Sprint's folder in the shared-intelligence repository |
| **Sprint Planning** | First weekday | The owner, with an agent | `planning.md`: Sprint Goal and criteria, backlog keys, environment assignments, observation objectives |
| **Daily Standup Summary** | Every day, by an existing scheduled task | An agent; the owner decides in the same session | `daily-scrum/YYYY-MM-DD/`: the engineering report, the Product Owner evaluation, the owner's decisions, and the prioritized to-do list |
| **Backlog refinement** | Continuous | The owner and the agents | Refinement candidates in each daily record; changes on the board |
| **Sprint Review** | Last weekday | The owner, with an agent | `review.md`: each criterion met or not, a written re-grade, roadmap adaptation |
| **Sprint Retrospective** | Last weekday, after the Review | The owner, with an agent | `retrospective.md`: systemic improvements and candidate actions |

- **Agent reports are not records until approved.** A daily record is an agent report until the
  owner merges it to the default branch; until then it is cited as pending.
- **The Daily is a report and a decision, not a meeting.** It reconciles the board, the
  repositories, CI and the CAPA register, evaluates technical debt and priorities, and notifies the
  owner only when a human decision is needed. The owner decides in the same session, one question at
  a time (the Product Owner Reasoning Drill's decision mode), and the session ends with a prioritized
  to-do list. Nothing is executed until the owner acts on it.
- **Retrospectives read evidence.** For the Sprint's dates, they read the CAPA register, the
  board's history, pull requests and CI runs, and the agents' handoffs, and look for systemic
  causes: recurring defect fingerprints, blocked chains, rework. Actions go to existing tickets or
  to the `capa-issue` process, and stay candidates until the next Planning.
- **Outcomes are labelled.** Every retrospective claim is marked as an actual result (with its
  evidence), an owner decision, agent execution, or an inferred conclusion.

---

### Daily Scrum execution contract

Apply to the parent Factory and each sub-factory, regardless of agent. Load the approved environment pin through [Skill Application](../06_AgentZone/skills/skill-application/SKILL.md). Environment bindings and the authorized operating procedure own schedules, connectors, permissions, record locations, and the reporting mechanics. Each stage's record persists in the shared intelligence store the bindings name ([Skill Application](../06_AgentZone/skills/skill-application/SKILL.md#bindings)) through its approved publication and verification route. Verify that authorized agents can retrieve it there. A stage whose record could not be persisted or retrieved is reported as a blocker, never as saved.

Before the opening assessments, use existing context acquisition to retrieve the latest validated Factory Handoff. Detect any newer unresolved Session Closure checkpoint in the authorized store and carry forward its evidence and questions as pending. A later validated handoff that explicitly resolves the checkpoint supersedes its pending state. Reconcile against current evidence without inferring Owner approval.

### 5W1H

Use 5W1H when initiating a Sprint, defining significant new work, or evaluating a significant proposed change. Record the answers in the existing planning, scope, or decision record. Reuse confirmed answers for routine work and ask only for material gaps.

- **What** covers scope, objective, and deliverables.
- **Why** covers the problem, business value, and engineering justification.
- **Who** covers responsible agents, stakeholders, reviewers, and decision authorities.
- **Where** covers affected repositories, environments, systems, and components.
- **When** covers timing, dependencies, sequencing, and deadlines.
- **How** covers the approach, applicable skills, verification, and acceptance criteria.

### Prompt and harness evaluation

During Daily Scrum context acquisition, compare changed instructions and recent execution evidence with the latest authorized baseline. Apply the relevant portions of Anthropic's [Prompt Audit](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/claude-api/shared/prompt-audit.md) and [Harness Audit](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/claude-api/shared/harness-audit.md). For significant changes to skills, governance, architecture, or agent procedures, apply targeted checks to affected paths and dependencies in the existing evaluation. Reuse prior evidence for unchanged surfaces.

Use the published procedures at commit `c82f95bc9d46711013adb11f692bcd915f559ce0` under the [Apache 2.0 license](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/claude-api/LICENSE.txt). Their read-only methodology is portable. Claude Code commands and provider-specific observations require the corresponding runtime.

Record the affected source, observed variance, confidence, and proposed KEEP, SIMPLIFY, CONSOLIDATE, or REMOVE disposition in existing Engineering Intelligence. Carry material findings into Product Owner evaluation. Use existing CAPA reconciliation for qualifying exceptions. Distinguish observed costs and failures from estimates. Compare like-for-like evidence on conflicts, pin selection, duplicate reads, Owner interventions, tokens, or latency where available. A finding grants no remediation authority.

1. **Engineering Intelligence.** Reconcile operational scans, work records, exact-revision verification, handoffs, and CAPA evidence. Apply Fowler's Technical Debt Quadrant only when the decision context is supported. Assess principal and interest separately and surface missing estimates. Record every processed opportunity, including unsuccessful investigations. Capture the repository and issue, problem, investigation, evidence, proposed solution or its absence, blocker, applicable CAPA reference, resume condition, disposition, and next eligible opportunity. Distinguish a complete empty scan, no viable solution, blocked execution, and successful verification of a stated scope. A report can be complete with zero pull requests.
2. **Product Owner Intelligence.** Use [Product Owner Reasoning Drill](../06_AgentZone/skills/product-owner-reasoning-drill/SKILL.md) to apply MoSCoW for the named timebox and RICE only when inputs are evidenced. Preserve dependencies, deadlines and authorized WIP.
3. **Owner decisions.** Use the drill's decision mode. Ask only material questions, one at a time, and retain the final answers and unresolved decisions.
4. **Prioritized actions.** Consolidate the evidence and Owner decisions into the existing to-do list, including ownership, dependencies, and authorization. Report pending or blocked actions without executing them.

Use the pinned [Blocker Disposition and Continuation skill](../06_AgentZone/skills/blocker-disposition-and-continuation/SKILL.md) where available. Execution handles a qualifying blocker at the affected stage. Daily Scrum consumes that disposition and reconciles unresolved or missed ones within its existing authority. Reuse [CAPA Exception Handling](../06_AgentZone/skills/capa-exception-handling/SKILL.md) for qualifying failures or near misses. A report grants no execution, publication, or tracker authority.

---

## 4️⃣ Continuous Improvement and Shared Intelligence

- **CAPA is the corrective memory.** Every finding is journaled, ranked and tracked to closure in
  the register (`AGENTS.md`, Observability Rules); the retrospective reads it rather than copying it.
- **Shared intelligence is one environment with many producers.** Handoffs, daily and Sprint records
  live in one private repository both agents read, next to the standards and the register they
  link to. A memory provider may cache them for an agent, but the repositories stay the record.
- **The factory improves itself under governance.** New versions of factory capabilities follow the
  lifecycle in `01_Software_Factory.md` §5: built through DEV, observed in QA, approved for PROD.

---

## 5️⃣ Where It Differs from the Scrum Guide

| Scrum Guide | Agentic Scrum | Why |
| :--- | :--- | :--- |
| Product Owner and Scrum Master are separate accountabilities, usually different people | One person holds both, and approves every merge | There is one human |
| Developers are people | The Developers are two AI agents, directed by the owner | Execution is delegated; judgment and approval are not |
| The Daily Scrum is a 15-minute event of the Developers | An asynchronous, evidence-linked report, then the owner's decisions in the same session | The agents work in sessions, not in shared time |
| Sprint Goals are commitments the Scrum Team crafts | The owner sets them, with measurable criteria; when a full goal is not realistic, a Sprint-level step toward it is chosen instead | Honest forecasting over arbitrary deadlines |
| Teams commonly track Sprints on a Scrum board | A Kanban board, with the Sprint Backlog listed in the planning record | One workflow for development and CAPA work |

---

## 6️⃣ Implemented and Proposed

| Capability | State |
| :--- | :--- |
| The board, one workflow, evidence maturity | Implemented |
| The CAPA journal and register | Implemented |
| Shared handoffs between the agents | Implemented |
| Agents opening pull requests under their own GitHub App identity | Implemented and verified |
| Daily reconciliation task | Implemented (KAN-94). |
| Four-stage Daily Scrum and its records | Demonstrated in interactive QA. The reviewed record and independent verification evidence are retained in the authorized shared-intelligence store. |
| Structured OSS opportunity dispositions | Documented in the operating procedure. The procedure change passed independent CI. Normal-run behavior with the updated format remains pending observation. |
| Blocker-aware continuation | The shared skill is active in QA. Interactive continuation has been observed. Unattended invocation and scheduled Daily Scrum reconciliation remain unverified. |
| Monthly Planning, Review and Retrospective records | Proposed; first Sprint December 2026 |
| A dedicated Scrum calendar | Proposed; not connected |
| Environment enforcement by Genesis | Proposed (§5 of `01_Software_Factory.md`) |

Sprint results are added after a Sprint Review with supporting evidence. Capability status updates cite the level of evidence actually achieved.

---

## Principle

Scrum's events are kept because they make the work inspectable, not because the Guide requires
them. Where one person and two agents differ from a Scrum Team, the difference is written down.
