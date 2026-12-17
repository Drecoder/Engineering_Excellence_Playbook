# The Software Factory

*The capstone of the playbook: the workshop where the craft of software engineering is practiced,
by every rule the playbook teaches.*

The zones before this one say how we build. The software factory is where that is done: a workshop
of repositories, each a bench with one job, that turns an approved requirement into a released
artifact. It builds anything; it is not tied to one product. And it is held to the same rules as
the work that comes out of it, so the factory is also the playbook's proof that its rules work
together.

This page describes the factory's own repositories and how they work with one another. The
platform map, trust boundaries, and status of every stage are in `ARCHITECTURE.md`; the rules for
each bench are in the standard it links to. The patterns the factory attaches to every platform it
builds (DataOps, FinOps, MLOps, SecOps), and the runs that build them, are in
`02_Platform_Patterns.md`. How the owner and the agents plan, inspect and improve the work each
month is in `03_Agentic_Scrum.md`. For OSS project onboarding and delivery evidence, see the
[OSS Sub-Factory Delivery Baseline](04_OSS_Sub_Factory_Delivery_Baseline.md).

---

## 1️⃣ Why It Is the Capstone

Every zone of the playbook lands on a bench in the factory.

| Zone | Where it shows up in the factory |
| :--- | :--- |
| `00_UniversalStandards` | The lifecycle, Definition of Done, security, governance, reuse, autonomy, containers, supply chain, test quality, and central CI that every bench follows, and that the central CI, Genesis, and the compliance authority enforce |
| `01_FrontendZone`, `02_BackendZone` | What the Builder writes and what CI's gates, rig's `ARCH-*` checks and the Policy Engine hold it to |
| `03_InfrastructureZone` | How Genesis and the platform are built, and the Builder's IaC stack |
| `04_OperationalRunbooks` | Incidents, rollbacks, and alerts for the factory and for what it ships |
| `05_Metadata` | Red/Green decisions, which the gates turn into pass or block |
| `06_AgentZone` | The Builder, the orchestrator, intake, the compliance authority, and the notepad |

## 2️⃣ The Benches

All repositories are under `Drecoder`. The playbook is public: it is the public face of the work.
Every factory repository is private, and one private repository can call another's reusable
workflow, so all of them can call the private central gate.

| Repository | Bench | Kind | Takes in | Puts out |
| :--- | :--- | :--- | :--- | :--- |
| `Engineering_Excellence_Playbook` | The rulebook: standards, `AGENTS.md`, contracts in `schemas/` | Rules | Reviewed changes to the standards | `.playbook/`, vendored into every other repository at a pinned commit |
| `Genesis` | Guardrails and vending: the governance hierarchy, `GOV-*` per cloud, new projects, messaging and storage modules | Infrastructure | The governance baseline | Governed cloud projects and the shared infrastructure the services run on |
| `sovereign-vpc-gcp` | The shop floor: private network, state, federated identity, runners, observability, inference, and the central CI factory (`gates.yml`) | Infrastructure | Every repository's pull requests | Gate results, runner capacity, the OTLP collector, self-hosted models |
| `aws-builder-agent` | The Builder | Actor | `builder.spec.v1`, an approved task, and from the second attempt the CI report | Code or infrastructure built in a sandbox, `builder.result.v1`, a pull request, and fixes to its own change |
| `rig` | Measurement: deterministic lift, `ARCH-*` static and trace checks, features, the symbol index | Tool | A repository and a test run's traces | `evaluation_unit.v1`, `features.v1`, `symbol_index.v1` |
| `compliance-authority` | Final inspection: evidence verification, evaluation, release tokens, and the deployment guard | Service | `compliance_submission.v6` with CI-signed evidence | An append-only evaluation record and a single-use `release_token.v1` |
| `agent-notepad` | Working memory: a folder per agent and task, a sealed, hash-chained page at each push | Service | `notepad_op.v1` operations | `notepad_manifest.v1`, named in each commit's `Notepad-Manifest` trailer |
| `factory-orchestrator` | The dispatcher: a thin orchestrator that leases one approved ticket at a time, hands it to the Builder, reads the CI result, and bounces it back up to the attempt limit and the budget | Service | Tickets the owner moved to Ready, and CI results | A validated `builder.spec.v1` for the Builder, and ticket transitions |
| Quality evaluator | Measurement, inside CI: runs the pinned complexity, coverage, mutation and audit tools and normalizes their output (`00_UniversalStandards/17_Quality_Policy_Engine.md` §2–3) | Tool | A commit, its tests and its dependency manifests | `quality_metrics.v1` for the change and for its merge base |
| Policy Engine | Decision, inside CI: applies `quality_policy.v1` to the two metrics files, with no network, database or model | Tool | `policy_evaluation_request.v1` and the files it names by digest | `policy_decision.v1`: PASS, BLOCK or QUARANTINE, with one finding per failed rule |

The **architect** is a role, not a repository: it turns the owner's plan into a spec and posts it to
the board's Backlog. It may be a person or an agent; either way it never builds or approves.

## 2️⃣a The Workspace

Checked out on a machine, the factory is laid out the same way it is designed: one folder per
bench, and every repository and worktree of that bench inside it. Anyone, person or agent, can tell
from a path which bench they are in.

```text
<workspace>/
  <bench>/
    <repository>/            the main checkout
    worktrees/<short-name>/  one per branch in progress, named for the work
```

| Bench folder | Holds |
| :--- | :--- |
| `builder/` | `aws-builder-agent` |
| `rig/` | `rig` |
| `notepad/` | `agent-notepad` |
| `compliance/` | `compliance-authority` |
| `orchestrator/` | `factory-orchestrator` |
| `measurement/` | The quality evaluator and the Policy Engine |
| `platform/gcp/`, `platform/genesis/` | `sovereign-vpc-gcp`, `Genesis` |
| `playbook/` | Worktrees of `Engineering_Excellence_Playbook` |
| `specs/` | The factory's specs |

- **New repositories are cloned straight into their bench folder,** never at the workspace root.
  A repository that fits no bench gets its bench first: a row in §2 and a folder here.
- **New worktrees go in the bench's `worktrees/`:** `git worktree add <bench>/worktrees/<name> <branch>`,
  named for the work (`scanners`, `cost-ledger`), not for the repository.
- **Checkouts move only through git.** A worktree moves with `git worktree move`; a moved main
  checkout is relinked with `git worktree repair`. A plain file move breaks git's links between
  them.
- The playbook's own main checkout stays where it is; only its worktrees live under `playbook/`.

### Repository onboarding

Apply Work Scope Confirmation before repository creation. Search the intended owner for exact and near-identical names, including case and separator variants. Resolve plausible duplicates before creation. Verify canonical name, visibility, purpose and ownership and retain the repository ID.

Before Git initialization, resolve the working directory and its parents, including links and junctions. Require a dedicated directory under the approved bench. Reject the user's home directory, bench root, paths outside the bench and targets inside existing checkouts. Verify the actual working directory and remote before the first commit or push.

Verify bootstrap separately from ordinary delivery. The Owner or existing approved provisioning route seeds the default branch and installs the canonical pinned agent PR caller where applicable. Agents never push directly to main. Confirm Genesis authorization, App access, branch protection and applicable independent CI. A federation rejection blocks delivery at the identity boundary. Keep the prepared branch and route the authorization through Genesis.

Automate authorized lookups, local checks, branch preparation, pushes and evidence retrieval through the existing interfaces. Reserve bootstrap, permission changes and review or merge for the roles authorized by the existing controls. Verify the ticketed agent branch and push, App-authored PR, independent CI at the exact PR head, human merge and default-branch read-back. Store verified identity, local path, revisions, caller pin, authorization, protection, CI and PR links in Shared Intelligence. Record missing controls and the minimum remaining Owner action.

Use the [onboarding reference checks](../tests/contracts/repository_onboarding_reference.py) for local and evidence-contract verification. Verify host and CI attestations from the actual repository.

## 3️⃣ How the Benches Work Together

A change moves through the factory in this order (`ARCHITECTURE.md` §3 draws it). Today most
handoffs are a pull request, a file, or an in-process call. The target is that every handoff is an
event on the backbone carrying a claim check (`ARCHITECTURE.md` §5); release tokens never ride it.

| From | To | Through | Status |
| :--- | :--- | :--- | :--- |
| Playbook | Every repository | `.playbook/`, synced by the playbook's action and checked byte-for-byte in CI | **Partial**: the Builder, notepad, and authority sync; rig vendors without the sync workflow; Genesis and `sovereign-vpc-gcp` do not vendor |
| Every repository | `sovereign-vpc-gcp` | `gates.yml`, called by full commit SHA | **Partial**: every factory repository calls it; Genesis since 2026-10-29, red on its legacy code |
| Genesis | Platform and services | Governed projects, guardrails, messaging and storage modules | **Partial**: the bootstrap slice and modules are pending for the agent loop |
| Intake | Builder | `spec.approved` on the Builder's queue; the spec is fetched by digest | **Design** |
| Board | Builder (MVP path) | The orchestrator polls the Ready column, leases one ticket, and hands the Builder a validated `builder.spec.v1` | **Design**: decision logic built on in-memory fakes; no Jira adapter yet |
| Builder | CI | The pull request calls `gates.yml`: tests, scanners, the ticket's acceptance tests, and the Policy Engine | **Partial**: the Policy Engine is not wired in |
| CI | Builder | A failing CI report, bounced back by the orchestrator (below) | **Design** |
| CI | Board | PASS moves the ticket to Awaiting Approval; QUARANTINE to Human; a failure at the limit to Blocked | **Design** |
| Builder | Notepad | The injected `Notepad` interface; a seal at each push | **Partial**: a library with local backends, no network boundary |
| Builder | rig | The rig-scan gate and `features.v1`, before the pull request opens | **Built** |
| Builder | Compliance authority | The scoping skill reads the registry; the submission carries CI-signed evidence | **Partial**: the authority runs as a CLI; the scoping skill is in progress |
| Compliance authority | Deployment guard | `release_token.v1`, on its own authenticated path | **Partial**: the guard is built, not wired into the apply pipeline |
| Orchestrator | Run record | Every Builder attempt: spec, transcript, diff, attested CI result and cost, keyed by ticket and lease token | **Design** (KAN-62) |
| Run record | Proof journal | Drafted CAPA entries from QUARANTINE, Blocked, budget, dead-letter and fence refusals, merged by the owner | **Design** (KAN-60) |
| Proof journal | Builder | `prior_findings`: a register slice matched to the ticket's scope, with the spec | **Design** (KAN-60) |
| People | Merge, then apply | Branch protection; the apply pipeline with its own identity | **Built** |

### The fix loop

The Builder and CI loop is the factory (owner decision, 2026-11-07, KAN-14). The Builder writes the
change; CI evaluates it; the owner approves the merge.

- **Acceptance tests come first.** Every ticket has acceptance tests written before the build. They
  carry spec conformance, run in CI, and must be shown to fail before the change that passes them.
- **CI is the only evaluator.** It runs the tests, the scanners, the acceptance tests, and the
  Policy Engine (PASS, BLOCK or QUARANTINE). There is no Reviewer agent and no separate fixer agent.
- **A failing report goes straight back to the Builder,** which fixes its own change. Retries carry
  the delta: what failed and the sealed notepad page, not the whole ticket again. Findings stay in
  the report; they do not become sub-tickets.
- **Loops end.** A ticket gets 3 attempts, counted by the board's automation, never by an agent,
  and stops at its $2.00 budget. A failure at either limit moves the ticket to Blocked with its
  history.
- **A pass waits for the owner.** The ticket moves to Awaiting Approval; the owner's merge approval
  is the only judgment step.
- **A quarantine is the owner's.** The ticket moves to Human with the `quality-quarantine` label,
  and nothing bounces it until the owner decides.
- **Every attempt is recorded, and the loop learns.** Each attempt is kept in the run record.
  The factory drafts a Proof journal and CAPA register entry from each QUARANTINE, Blocked,
  budget, dead-letter or fence refusal; the owner merges it, and the Builder receives the matching
  findings as `prior_findings` with its next spec (design: KAN-60, KAN-62).

### The board: one workflow for all work

Development work and CAPA work share one board and one workflow (`AGENTS.md` → Work Tracking
Rules). Only the way in differs: an approved spec, or a finding recorded in the journal and the
register.

| Column | Holds | Moved there by |
| :--- | :--- | :--- |
| Backlog | Recorded work: an approved spec, or a finding's ticket opened with its register row | Intake, or whoever records the finding |
| Ready | Work the owner has started. The orchestrator leases only tickets labeled `factory` | The owner, only |
| Build | A held lease: the branch, the local gate, the pull request, and the CI fix loop | The orchestrator, at lease |
| Awaiting Approval | A change CI passed. The owner's merge is the only judgment left | The board's automation, on PASS |
| Human | A step only the owner can take: a QUARANTINE, a decision, an owner-only action | The automation on QUARANTINE, or whoever names the owner's step |
| Blocked | The attempt or budget limit reached, with the ticket's history | The board's automation |
| Done | Merged and verified on the default branch; for a finding, fixed in the register too | After verification, never on an agent's claim |

- **Who acts is always visible.** Every open ticket shows whether the owner or an agent moves it
  next, so the owner's queue is the Human and Awaiting Approval columns.
- **The Features Map mirrors the board.** One map, keyed by ticket, finding and pull request
  IDs, holds every open item across the factory's repositories with its status and who acts next.
  It is synchronized with the repositories, the board and the register in every session, and every
  handoff cites its row IDs. It is a view, never a second tracker.
- **Review and QA are on the board but not yet in the workflow.** What they hold is an open owner
  decision; until it is made, no rule moves a ticket there.

### The board ticket's format (MVP path)

On the MVP path a factory ticket is the task. The Jira adapter reads it with no custom fields:
fixed `##` sections in the description, parsed strictly (owner decision, 2026-11-08, KAN-14).

| Source | Becomes in `builder.spec.v1` | Rule |
| :--- | :--- | :--- |
| Issue summary | `task.title` | 1–200 characters |
| `## Repository` | `repository.full_name`, `repository.base_branch` | One line: `owner/name @ branch` |
| `## Task` | `task.description` | Non-empty Markdown |
| `## Acceptance criteria` | `task.acceptance_criteria` | Bullet list, at least 1 item |
| `## Acceptance tests` (optional) | `task.acceptance_tests` | Bullet list of repository paths |
| `## Scope` | `task.scope.paths` | Bullet list of repository paths, at least 1 |
| The changelog entry for the move to Ready | `source` (who approved, when) | Read from Jira, never from the body |

- **Strict, never repaired.** A missing, empty, duplicated or malformed required section rejects
  the ticket before any lease or Builder call. Headings match exactly, in any order; text outside
  them is ignored; bullets are read in the style Jira returns.
- **The attempt counter is not in the body.** It is the issue property `factory.attempt`, written
  only by the orchestrator.
- **Decisions are named rules.** Every move the orchestrator makes is a named rule in code, never a
  model's judgment.

## 4️⃣ Rules of the Workshop

- **The playbook depends on no bench.** It describes the factory's repositories here; each one
  depends on the playbook, never the reverse (`00_UniversalStandards/05_Standards_Distribution.md`).
- **Contracts live only in the playbook's `schemas/`.** A bench vendors them; it never copies or
  redefines one.
- **No bench approves its own work.** Each is its own identity (`ARCHITECTURE.md` §4).
- **No model provider checks its own output.** The models that write a change and its acceptance
  tests come from different providers, and the architect's provider does not build from its own
  spec.
- **Only the owner starts work.** A spec enters the board in Backlog; moving it to Ready is the one
  trigger, and the orchestrator never picks up anything else.
- **Agents take only factory work.** Ready also holds the owner's hand-done work, so the
  orchestrator picks up only tickets labeled `factory`; a ticket without the label is never touched.
- **The factory is built by its own rules.** A bench that cannot meet the playbook is not built.
- **Benches built by hand are replaced by the factory.** MVP benches built by hand, on local
  backends behind injected interfaces, are later rebuilt by the agent loop.

## 5️⃣ Environments and Governed Self-Improvement

The factory improves itself, so its own capabilities (the infrastructure Genesis vends, the
orchestrator, the DDI harness, agent skills, a memory provider) move through environments like any
service. This section adds only the agent model. The environment rules it builds on are written
once elsewhere: separate environments with their own state and identity
(`03_InfrastructureZone/01_IaC_Standards.md`), the `dev`, `staging` and `prod` nodes of the hierarchy
(`00_UniversalStandards/08_Governance_Guardrails.md` §3), human-approved merges to staging and prod
(`00_UniversalStandards/07_Security_In_Depth.md` §3), promotion of one digest
(`00_UniversalStandards/12_Containers.md`), and agents holding no execution authority (`AGENTS.md`).

| Environment | What agents do there | What agents may write |
| :--- | :--- | :--- |
| **DEV** | Nothing: DEV is the development path (the repositories, pull requests, the central gates and the owner's approval), not an operating environment | Every change to code, infrastructure and configuration, as a pull request |
| **QA** (`staging`) | Normal builder work using the **candidate** versions of factory capabilities, plus any observation objectives the owner assigns | Operational data only |
| **PROD** | Normal builder work using the **approved baseline** versions | Operational data only |

- **Two kinds of write, kept apart.** *Operational data* is what agents record while they work:
  handoffs, daily and Sprint records, CAPA findings through the `capa-issue` process, ticket
  status and comments under the Work Tracking Rules, telemetry, run records and leases, and a
  capability's own data store. *A modification of deployed software or infrastructure* is any
  change to code, IaC, configuration, IAM, network or a deployed artifact. Agents make the second
  kind only as pull requests to DEV, which then pass the central gates, the owner's approval and
  promotion. Nothing else changes what is deployed.
- **The environment, not the agent, decides permissions.** Agents are interchangeable: any agent can
  hold the QA or PROD assignment, and the assignment is recorded data the owner edits (in the
  current Sprint's planning record), never a scheduler. Rotating agents changes which agent holds
  which assignment, never an environment's boundaries, deployed versions or governance.
- **Agent-side capabilities are versioned per environment.** A capability that runs inside an
  agent's own session (skills, the harness, a memory provider) has no cloud account; its
  environment is a pinned version reference: PROD uses the last approved version, QA a candidate.
- **QA is productive.** The QA agent is a builder doing assigned engineering work, not a test
  agent. Alongside it, it may carry observation objectives on a new capability (defects,
  regressions, retrieval accuracy, inefficiency). Material findings go to the `capa-issue`
  process; corrections go to DEV. Observation supplements the central gates; it never replaces
  them and never adds a mandatory review by another agent.
- **Factory capabilities start in `staging`.** Their verification happens on the DEV path, so their
  first operational run is in `staging`; no deployed DEV runtime is needed for them. Services the
  factory builds keep the deployed `dev` stage of `01_IaC_Standards.md`.
- **Genesis enforces it.** Each account or project sits under exactly one environment node, and
  workload and agent roles are denied any update to deployed code, configuration, IaC, IAM and
  network; only the apply pipeline changes them, after a human-approved merge. Each denial is shown
  failing before it counts. The DDI harness detects violations; it never enforces or approves.

### Shared Intelligence and workspace routing

The Parent Factory and every sub-factory use this section as the shared environment standard.
At session start and resume, every execution agent uses [Skill Application](../06_AgentZone/skills/skill-application/SKILL.md)
to resolve it at the assigned EEP revision. The existing
[Specs bindings](https://github.com/Drecoder/software-factory-specs/blob/main/skills/BINDINGS.md)
supply approved pins, and the current Sprint planning record supplies the assignment. A local
`AGENTS.md` or workspace configuration identifies the Factory, environment and Shared Intelligence
binding and points to these records. Governance stays in the approved EEP source.

For folder-backed workspaces, register each of the following as its own project root. Retain
existing operational record paths and automation references. Workspace roots point to the
canonical repositories and pinned revisions for their assigned work.

```text
<Factory or sub-factory workspace parent>/
  <Factory name> — DEV/
  <Factory name> — QA/
  <Factory name> — PROD/
```

The project name routes context. Establish execution authority from the authenticated workload
identity, current assignment and approved environment binding before work or writes. DEV routes
capability changes through internal PRs and central CI. QA observes the exact verified candidate
with its authorized identity, stores and evidence destinations. PROD uses the last approved
release for normal operations. A missing or mismatched binding, identity, assignment or pin
goes through the existing blocker disposition and preserves the current operational state.

Record the candidate revision or digest, exact-revision independent CI, QA acceptance evidence,
Owner approval and previous approved pin through the existing promotion records. Promote the
same verified revision through a reviewed pin change. Roll back to a previously approved
revision through the same route. Preserve stakeholder state, active work, handoffs and
schedules across candidate development and promotion. Continue the authorized scope of the
last approved PROD procedure while its replacement is in DEV or QA. When a capability has
no verified approved baseline, record that gap and keep that capability gated.

### The lifecycle of a factory capability

1. Version *n* runs in PROD.
2. An agent working in PROD develops version *n+1*, writing only to DEV.
3. Version *n+1* passes the central gates and the owner's approval, and is promoted to QA.
4. The QA agent uses it in normal work while observing its assigned objectives.
5. Defects become CAPA findings, and their corrections go to DEV.
6. Each corrected version is verified and promoted to QA again.
7. Once its acceptance criteria are met, the owner approves it for PROD.
8. Work on version *n+2* starts without disturbing the approved version.

The factory improves itself this way without any agent holding the authority to change what it
runs on.

---

## Principle

The playbook teaches the craft; the factory is the workshop where every rule is used at once, on
every piece of work, including the factory itself.
