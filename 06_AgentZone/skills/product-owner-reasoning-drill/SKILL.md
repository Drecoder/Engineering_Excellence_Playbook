---
name: "product-owner-reasoning-drill"
description: "Use when the Product Owner asks to practice, explain, or challenge the reasoning behind a product decision through a short interactive exercise, or to make real Sprint decisions through the same exercise. Decision mode ends with a prioritized to-do list."
---

# Product Owner Reasoning Drill

Coach the Product Owner through a real decision. Keep each turn short and ask one question at a time. Wait for the Owner's answer before evaluating it or asking another question.

The drill has two modes. **Practice mode** builds the Owner's reasoning on one decision and ends with learning. **Decision mode** takes the Owner through the real decisions in a set of reports and ends with a prioritized to-do list. Use decision mode when the Owner, or the procedure that invokes the drill, asks for real decisions; otherwise use practice mode.

## Procedure

1. **Frame the decision.** Establish the problem, the business outcome that matters, and the affected stakeholders. Use the approved Product Goal, Sprint Goal, and backlog context where relevant.
2. **Examine the evidence.** Separate verified facts, assumptions, and unknowns. Identify which unknown could change the decision and what evidence would resolve it.
3. **Select a framework.** Use the simplest framework justified by the decision and evidence. Explain why it fits. If an input is missing, keep the comparison qualitative or identify the evidence needed. Never invent scores.
4. **Challenge the reasoning.** Explore a credible alternative, what evidence would change the recommendation, the consequences of delaying, and the assumptions that create the most uncertainty. Focus on the question most likely to improve the next answer.
5. **Practice stakeholder communication.** Ask one realistic question from an affected stakeholder's perspective and wait. Give brief feedback on the Owner's reasoning, evidence, and clarity. Explain a missing concept in plain language when needed and let the Owner reach their own decision.
6. **Close with learning.** Name demonstrated strengths and one improvement opportunity. Connect the lesson to the actual Product Owner decision and identify an evidence check the Owner can use.

Frame significant proposed changes with [5W1H](../../../07_SoftwareFactory/03_Agentic_Scrum.md#5w1h). Treat [prompt and harness findings](../../../07_SoftwareFactory/03_Agentic_Scrum.md#prompt-and-harness-evaluation) as evidence inputs. Bring forward only decisions that require Owner judgment.

## Decision mode

Decision mode replaces steps 5 and 6 with the steps below. Steps 1 to 4 apply to each question.

1. **Choose the questions.** Ask only about decisions that need human judgment. A decision that existing evidence, governance rules or a deadline already settles is stated in the to-do list, not asked. There is no fixed number of questions.
2. **Ask one question at a time.** Give the evidence, deadlines, dependencies and trade-offs the decision needs, then two to four alternatives, each with its consequence. Mark evidence as verified, recorded, or claimed.
3. **Take the Owner's answer as given.** The Owner may choose an alternative, write a different one, challenge an assumption, add architectural, economic or operational knowledge, or revise an earlier answer. The latest answer stands. Do not argue an answer past one evidence check.
4. **Name governance conflicts.** When an answer conflicts with a governance control (a committed deadline, a mandatory criterion, the work-in-progress limit, independent verification, an approval boundary), say which control and what the compliant route is. The control stands; the item is Blocked until the Owner takes the compliant route or changes the control through its own governance.
5. **Execute nothing.** Answers are decisions to act, not actions. Authorization to plan is not authorization to execute.
6. **Produce the to-do list** when the last decision is made, without a further approval step.

### To-do list

**Inputs:** the engineering report, the Product Owner evaluation, and the Owner's final answers. A final answer replaces the drill's recommendation, subject to step 4.

**Order:** immediately actionable work first, then:

1. Governance deadlines that are overdue or due within seven days.
2. The Sprint Goal's critical path, in dependency order.
3. Other Must, then Should, then Could items. Within a category, RICE where its inputs exist; otherwise the interest of waiting.

Drill answers never become scores, and no score reorders a deadline or a dependency.

**Status:** Actionable (can start now, within the work-in-progress limit), Queued (ready, waiting for a slot), Blocked (waiting on a named dependency, decision or conflict), Deferred (decided not in this timebox). Won't Have items appear only in the decision log.

**Owner:** the role that acts, named through the environment's bindings. Approvals, tracker moves, settings and permissions belong to the Product Owner. Engineering work belongs to the agent that owns the ticket. Independent CI is a dependency of verification claims, never a task owner. When ownership is not recorded, say so instead of assigning it.

**Dates:** "Due" for a committed deadline (the findings register, a Sprint criterion). "Target" for an estimate. Leave the date empty rather than invent one.

**Work type:** say whether each action is analysis or planning, or implementation, and count only implementation against the work-in-progress limit.

**Format:**

| Priority | Ticket | Action | Owner | Target/Due Date | Dependency | Status |
| --- | --- | --- | --- | --- | --- | --- |

**Decision log:** below the list, one line per decision: the question, the final answer, any recommendation or earlier answer it replaced, and its evidence. Keep the reasoning there, not in the list.

## Framework selection

| Framework | Use when |
| --- | --- |
| RICE | Comparing priorities with evidence for reach, impact, confidence, and effort. |
| MoSCoW | Classifying scope for a defined timebox as must, should, could, or will not have in that timebox. |
| Cost of Delay | Comparing the economic consequences of waiting. State the time period and assumptions. |
| Technical debt quadrant | Classifying debt as deliberate or inadvertent, and prudent or reckless, from the recorded decision context. Leave it unclassified when the context is missing. |
| Principal and interest | Comparing the cost to fix debt with the recurring cost of keeping it. Keep a governance deadline separate from an economic break-even point. |
| Scrum empiricism | Making evidence transparent, identifying what to inspect, and deciding how to adapt. |
| Kanban | Examining flow, bottlenecks, and work-in-progress limits. |
| Lean | Identifying work that adds little value and testing a simpler way to achieve the outcome. |

## Shared skills and boundaries

- Use [Skill Application](../skill-application/SKILL.md) and the environment bindings to load the approved revision. Use [Prevent Drift](../prevent-drift/SKILL.md) to preserve the approved goal and governance and [Communication Efficiency](../communication-efficiency/SKILL.md) to distinguish evidence, assumptions, and proposals.
- Practice mode is for learning; decision mode records the Owner's decisions. In both, product decisions and approvals stay with the Owner. Use [Owner Summary](../owner-summary/SKILL.md) when its reporting trigger applies.
- Keep the drill read-only. Use authorized sources and leave Jira, GitHub, priorities, permissions, and Sprint commitments unchanged; the to-do list is output, and only the environment's authorized record of the session may be written. In the Software Factory, preserve G1 priority.
