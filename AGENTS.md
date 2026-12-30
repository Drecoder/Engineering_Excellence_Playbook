# AGENTS.md — Engineering Standards

The canonical, enforceable rule set of the **Engineering Excellence Playbook**
(`github.com/Drecoder/Engineering_Excellence_Playbook`). It applies to **everything that writes,
reviews, or runs code on the platform**:

- **Engineers**
- **Coding assistants** — Claude, Gemini, or any other; each tool reads this file directly or
  through a thin shim (e.g. `CLAUDE.md` imports it)
- **The platform's own agents and services** — Builder, Reviewer, rig, and anything added later.
  For these, the rules are enforced by platform controls (schemas, tool allow-lists, identities,
  `SEC-*` and gate policies), not by the agent reading this file

The rules are model- and vendor-neutral. This file is vendored into consumer repos as
`.playbook/AGENTS.md` by the playbook's GitHub Action, pinned per repo (see
`00_UniversalStandards/05_Standards_Distribution.md`), so **keep every rule repo-agnostic**.
All doc paths below refer to the playbook repo.

See `README.md` for the full principles/philosophy and `00_UniversalStandards/` →
`06_AgentZone/` for the detailed zone docs. The rules below are the enforceable, mechanical
subset (IaC and Node/TypeScript). They narrow the general philosophy in
`03_InfrastructureZone/01_IaC_Standards.md` (plus `01a_GCP_Specifics.md` /
`01b_AWS_Specifics.md`) and `02_BackendZone/` to concrete gates.

## IaC Rules

- Use **Terragrunt** (HCL) to orchestrate Terraform — do not call bare `terraform` directly
  in new work. This includes bootstrap units (`live/_bootstrap/…`).
- Every Deployment Unit declares a class: `persistent` or `ephemeral`. Ephemeral units carry a
  TTL label, are destroyed only through the apply pipeline, and are swept by a scheduled cleanup.
- Keep state configuration DRY: define backend/provider config once in a root `root.hcl`
  and have child `terragrunt.hcl` files `include` it rather than repeating backend blocks.
- Keep modules isolated — a module must not reach into another module's state or resources
  directly; pass values across modules via `dependency` blocks / outputs only.
- Never mix a **structural** change (moving/renaming resources, splitting modules, changing
  state layout) with a **behavioral** change (changing resource arguments/behavior) in the
  same refactor step. Split them into separate commits/PRs so `terragrunt plan` stays easy to
  read and diff. Sequence refactors per `00_UniversalStandards/06_Module_Refactor_Framework.md`.
- Compute runs only when called: CI runners, build agents, and inference VMs are at zero when no
  work is queued. A minimum above zero needs a reason in the unit's design
  (`03_InfrastructureZone/05_Cost.md` §3a).

## TypeScript / Node Rules

- Enforce strict type checking: `tsc --noEmit` must pass with `strict: true` in `tsconfig.json`
  before work is considered done.
- Exported interfaces are a platform contract (see `02_BackendZone/01_API_Architecture.md`) —
  never change their shape without updating all consumers in the same change, and never
  silently widen/narrow an exported type.

## Application Architecture Rules

How services are shaped (rationale in `02_BackendZone/05_Application_Architecture.md`).

- **Start as a modular monolith.** Split a module into its own service only for a measured reason
  (independent scaling, failure isolation, ownership, a different runtime or security boundary),
  recorded in the change that splits it.
- **Module cohesion and separation of concerns.** Each module has a cohesive responsibility, a
  clearly defined boundary and explicit dependencies. Related behaviour stays together; unrelated
  responsibilities are separated, so each part can be understood, tested, reviewed, maintained and
  changed independently. Boundaries follow responsibility and behaviour, never file length,
  mutation counts or CI cost, and a split adds no abstraction its responsibilities do not need.
  Refactoring an existing module preserves its observable behaviour and contracts, in incremental
  structural pull requests that are independently verified and kept apart from functional changes
  (`00_UniversalStandards/06_Module_Refactor_Framework.md`). Smaller mutation scope, smaller change
  impact and steadier CI time are expected consequences of sound modular design, not the criteria
  that justify it. This applies within the modular monolith and never by itself makes a module a
  separately deployed service
  ([EEP #155](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/155)).
- **Each service owns its data.** No other service reads or writes its store; data crosses
  boundaries only through versioned APIs or events.
- **No network call inside a database transaction.** Connection pools are sized with Little's Law
  and bounded like any Governor.
- **Schemas change by expand, then contract**, one reversible step per change; dropping the old
  shape is irreversible and always human-approved.
- **Events are published through a transactional outbox**; consumers record processed event IDs
  (inbox) and are safe to replay. Multi-service workflows are sagas with compensating actions, never
  distributed transactions.
- **Every queue states its ordering and DLQ policy**, and carries trace context in message headers.
- **Large payloads travel by claim check:** messages carry an object reference and its SHA-256;
  consumers verify the digest before use and dead-letter a mismatch.
- **Every remote call has a timeout**; retries only for idempotent operations, with backoff, jitter,
  and idempotency keys for writes.
- **Never cache an authorization decision** longer than the credential it rests on.
- **Every service has a design record before it is built** (`schemas/service_design_record.v1.schema.json`;
  `00_UniversalStandards/16_Service_Design_Record.md`): its capacity estimate, SLIs and SLOs, recovery
  objectives, and a class from `schemas/data_classes.v1.json` for every store. The record is valid
  against its schema and passes the relationship rules of the versioned rule set it names
  (`schemas/design_record_rules.v1.json`). Value data (money, approvals, release tokens, leases,
  ledgers) lives only in a strongly consistent class, and replication never counts as a backup.
- **Execution is ephemeral; continuity lives in persisted state.** Runners, functions and agent
  sessions exist while work runs and return to zero. A service or agent rebuilds from its
  definitions, its stores and Shared Intelligence, never from a running instance. Interrupted work
  resumes through fenced leases and idempotent side effects, every backup is restore-tested with
  telemetry as its evidence, and the latest record is resolved through its manifest
  (`00_UniversalStandards/16_Service_Design_Record.md` §3a).
- **The rules are checked from one file.** Each rule has an `ARCH-*` ID in
  `schemas/architecture_rules.v1.json`. rig runs its static checks on the diff and its trace checks
  on the targeted test run's traces; the Reviewer's `architecture` lens rubric is generated from the
  same file, only for the rules matching what the unit touches. A span missing an attribute a check
  needs is unverifiable, never compliant.

## Container Rules

How work runs and how images are built (rationale in `00_UniversalStandards/12_Containers.md`).

- **Everything runs in a pinned container.** Builds, tests, linters, scanners, benchmarks, and
  verification run in a container image pinned by digest, the same image locally and in CI. A
  result names the image it ran in; a result from host-installed tools is provisional.
- **Pin completely:** base images by digest, packages by exact version with a lockfile, downloaded
  binaries by checksum. Tools with conflicting dependencies get separate environments.
- **Images are multi-stage, minimal, stateless, and non-root**, run one process in exec form, take
  configuration from the environment, and are built once and promoted by digest.
- **No secrets in images** (`ENV`, `ARG`, or layers); use build secrets and a secret manager.
- **Every service ships an image,** because everything runs in the cloud as a container. The central
  gate builds it, runs its tests inside it unprivileged with no network, and scans it; a repository
  that runs nothing (docs, infrastructure) declares why instead. An image finding is fixed at its
  source, never excepted.

## CI Rules

One factory for every repository's gates (rationale in `00_UniversalStandards/15_Central_CI.md`).

- **CI lives in one reusable workflow:** `Drecoder/sovereign-vpc-gcp/.github/workflows/gates.yml`.
  A consumer has one caller file that calls it and passes inputs. No per-repo or per-module CI, no
  copied setup steps, no caller-local actions (`./.github/actions/...`).
- **Callers pin it to a full commit SHA,** never a tag or a branch, and repin through a reviewed
  pull request. After a squash merge, callers repin to the merge commit.
- **The factory is self-contained:** it installs its own pinned, checksum-verified toolchain, keeps
  gate tools and project dependencies in separate environments, and reads nothing from the caller
  but its code and configuration files.
- **Inputs are a contract** (`runs-on`, `fixture-paths`, `exclude-paths`, `run-tests`,
  `install-bubblewrap`, `single-job`, `disk-need-gb`, `image-target`, `image-test-target`,
  `image-context`, `image-dockerfile`, `image-disk-need-gb`, `no-image-reason`): never renamed,
  removed, or repurposed without updating every caller. A caller that needs more asks for an input.
- **Every job starts with a disk preflight and ends with its low point.** The preflight deletes
  only preinstalled toolchains no gate uses, only until the job's measured need is free, and fails
  at once when it cannot be met; the report warns under 5 GB. Needs come from measured low points,
  never from guesses.
- **Every vulnerability scanner goes through one severity gate** (CRITICAL or CISA KEV, failing
  closed).
- **Scanners see all code.** Frozen copies and fixtures skip only the build gates (format, lint,
  type check, tests) through `fixture-paths`. Every scanner still scans them, and a real finding
  there blocks like any other. `exclude-paths` hides code from every gate except secret scanning,
  so it needs a reviewed reason.
- **Every job is bounded** by `timeout-minutes`. A job's timeout does not cover time waiting in the
  queue, so queued-job age needs its own alert.
- **Checks run when something changes or when someone asks, never daily.** The one exception is
  a **security run**: a scan of unchanged code or its dependencies for newly published vulnerabilities
  or upstream security releases (Dependabot, `npm audit` and equivalents). It may run daily. Tests,
  mutation runs, and governance, drift and register checks are not security runs. Every gate on a pull
  request stays.
- **Find the inefficiency before buying capacity.** A job that outgrows its timeout or its runner is
  first measured: where the time goes, and whether the code's structure or the way tests run causes
  it. A timeout or capacity increase needs that measurement and a reviewed reason; it never stands
  in for an architectural or execution fix
  ([EEP #155](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/155)).
- **Write each gate's script once.** A gate's script is shared by every job shape. The gates run as
  one job (`single-job`) on a runner pool that starts a fresh VM per job, and on hosted runners
  where most gates take under a minute, since each job is billed rounded up to one. A repository
  whose gates are long enough to need parallel jobs per stack keeps them. A caller sets
  `single-job` only when its protected branch requires the `Gates verdict` check: the per-stack
  jobs are then skipped, and the code host counts a skipped required check as passing.
- **Pay only for the current head.** Each caller cancels a pull request's running gates when a newer
  push replaces them (`concurrency` with `cancel-in-progress`), never a run on a protected branch.
- **Fix CI failures in the factory, and the factory tests itself.** Fixtures in `tests/gates/` run
  the real gate on every change to it, in both job shapes, and each check is shown to fail on the
  defect it guards against before it counts. A skipped job is not a pass. Consumer repins remain
  the test of each consumer's own code.
- **Read every red check's log.** A failure that looks like the expected one is still read; an
  assumed cause hides the real one.
- **Keep the protected branch green.** Protected branches maintain a passing baseline for every
  applicable mandatory verification control. A failed or skipped mandatory check is never passing
  evidence, and an explanation of a failure does not substitute for independent verification.
  Resolve root causes without suppressing controls, weakening tests or accepting exceptions.

## Supply Chain Rules

Know what goes into every artifact and prove where it came from (rationale in
`00_UniversalStandards/13_Supply_Chain.md`).

- **Pin every input:** packages by exact version in a committed lockfile, base images by digest,
  downloads by checksum or signature, actions by commit SHA. Update pins through gated pull
  requests, never through floating ranges.
- **Every released artifact has an SBOM** and a keyless signature from the pipeline's identity,
  with provenance; deploys admit only artifacts whose signature verifies. The deployment guard
  verifies signature, provenance, and a single-use release token, then attests the digest with a
  key only it holds; Cloud Run's Binary Authorization runs only attested digests, so a direct
  deploy is refused too.
- **Keyless signing is the default; a KMS key is an exception the Owner approves.** Keyless signing
  names the repository and workflow in a public log. Where either is confidential, the Owner may
  explicitly approve, for one named artifact, a signature from a non-exportable cloud KMS key that
  only the publish identity can use, sent to no public log. A private repository does not qualify by
  being private. Independent verification of the signature, provenance, deployment by digest, least
  privilege, and human authorization to deploy all still apply.
- **A component built from source is invisible to scanners.** Pin its source by checksum, and fail
  CI when its upstream security channel (e.g. the distribution's security release) ships a newer
  version.
- **Licenses are checked against a reviewed policy** (`schemas/license_policy.v1.json`); a denied
  license blocks, and a review-required or unknown one goes to a person.

## Test Quality Rules

A passing suite counts only if its tests could fail (rationale in
`00_UniversalStandards/14_Test_Quality.md`).

- **No committed `.only` or `.skip`, and every test asserts**; expected failures are asserted
  precisely.
- **Acceptance tests cover approved, built work.** A mandatory acceptance test maps to an approved
  requirement and implemented code. A test for a new capability is committed failing in the same
  pull request that implements it, never left failing on the protected branch for roadmap work,
  which stays in its ticket. A placeholder test without a meaningful assertion is not committed, a
  test made redundant by stronger equivalent coverage is removed, and deferring or retiring an
  acceptance criterion cites the approved product decision. None of this may weaken regression
  coverage or a security control to get green; recurring exceptions caused by test design are
  remediated at the root through CAPA (EEP #152).
- **Agentic workflow verification and evaluation:** every approved, implemented workflow node
  and feasible transition maps to an executable assertion, including required skill invocation,
  state and evidence contracts, failure recovery and human authorization. Test actual skill and
  adapter behavior separately from mocked routing; evaluate model-dependent decisions against
  versioned criteria, never instead of deterministic controls. Require relevant end-to-end
  acceptance evidence before claiming operational readiness. Follow
  [Test Quality](00_UniversalStandards/14_Test_Quality.md#agentic-workflow-verification-and-evaluation)
  and the existing event-driven CI and promotion rules.
- **Changed-line coverage is reported** on every pull request and each repository holds its
  coverage floor; **mutation score** is tracked with a floor. The floors live in each repository's
  `.ci/quality.v1.json` (`schemas/quality.v1.schema.json`); a missing file fails the gate closed.
- **One pure Policy Engine decides PASS, BLOCK or QUARANTINE** from normalized metrics
  (`quality_metrics.v1`) for the change and its merge base, against `schemas/quality_policy.v1.json`
  (`00_UniversalStandards/17_Quality_Policy_Engine.md`). It has no network, database or model
  calls, recomputes every score from raw counts (CRAP = CC² · (1 − Cov)³ + CC), and gives the same
  decision for the same inputs.
- **Ratchet the past, zone the new.** No existing function's CRAP, and no module's mutation score,
  complexity or coverage, gets worse than its baseline. New functions need CRAP ≤ 15 and coverage
  ≥ 80%. New and changed code in the red zone (CRAP > 30, complexity > 20, mutation < 50%) or with a
  critical or KEV vulnerability quarantines; the yellow zone blocks. A missing or mismatched
  baseline blocks, never passes.
- **Only the owner lifts a quarantine,** by a fix or an expiring `ci_exceptions.v1` entry; evidence
  rules are never excepted.
- **A flaky test is a defect:** rerun once at most, then fixed or quarantined with an owner.
- **Verification is efficient without losing detection.** A suite avoids redundant process start-up
  and repeated work, since mutation testing multiplies every second of it by the number of mutants.
  Any change to how tests run keeps their isolation from shared state, their coverage and the
  mutants they kill, shown by comparing both ways before adoption; the floors never move to save
  time. A runtime feature still marked experimental may be adopted per repository with that
  evidence, never required across repositories
  ([EEP #155](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/155)).

## Anti-Pattern Rules

One catalog, two consumers (rationale in `00_UniversalStandards/11_Anti_Pattern_Catalog.md`;
catalog in `schemas/antipatterns.v1.json`).

- **rig and the Reviewer read the same catalog** and normalize detector hits to
  `antipattern_finding.v1` identically, proven by the shared conformance vectors.
- **Map existing tools before writing checks.** A custom rig check exists only where no tool covers
  the pattern, and is marked `custom`.
- **Anti-pattern findings are advisory and never block** in v1. The CI gate's own thresholds are
  unchanged by the catalog.
- **Verified means run:** a mapping is `verified` only when the tool ran on the rule's positive and
  negative cases in the pinned toolchain image. Promotion needs measured precision, never an
  assumption.

## Work Tracking Rules

All work, development and CAPA alike, is shown on one board and moves through one workflow
(rationale and the columns in `07_SoftwareFactory/01_Software_Factory.md` §3).

- **All work is a board ticket.** Development work enters as an approved spec; a CAPA finding enters
  as its register row. Either way, the ticket exists before the work starts, even when the work is
  done the same day. A ticket carries several findings only when one change closes them all.
- **One workflow for every ticket:** Backlog, then Ready (only the owner moves it there), Build,
  then Awaiting Approval on a pass, Human when the owner must decide, Blocked at the attempt or
  budget limit, and Done. Moves follow named rules and recorded evidence, never an agent's say-so.
- **Done means merged and verified on the default branch.** A finding's ticket also waits for the
  register: it reaches Done only when every finding it carries is fixed or closed there, with its
  verification. A ticket is never Done over open work.
- **Every change cites its ticket.** Pull requests, commits, journal entries and handoffs name the
  ticket, finding or pull request they belong to, so each piece of work traces both ways.
- **Drift is corrected where it is found.** Finished work with no ticket, a ticket whose status
  disagrees with its pull requests or findings, or a ticket left open after its work merged is
  drift, corrected in the session that finds it.

## Observability Rules

Telemetry ships with the first line of code, not after the feature works (see
`02_BackendZone/04_Telemetry_Standards.md`, `docs/RED_METHOD.md`, `docs/USE_METHOD.md`,
`metrics/promql/MASTER_INDEX.md`).

- Every new service or agent emits **traces, metrics, and logs** through the OpenTelemetry SDK
  (`@opentelemetry/sdk-node`) over OTLP. Telemetry setup loads before any application code.
- Never hard-code collector endpoints or credentials — configure via `OTEL_SERVICE_NAME`,
  `OTEL_EXPORTER_OTLP_ENDPOINT`, and `OTEL_EXPORTER_OTLP_HEADERS` only.
- Logs are structured JSON and carry `trace_id` / `span_id` so every log line links to its trace.
- Every service exposes RED metrics (rate, errors, duration histogram). Every Governor exposes
  `governor_active_tasks`, `governor_max_limit`, and `governor_wait_duration_seconds` per
  `00_UniversalStandards/04_CONCURRENCY_GOVERNORS.md`.
- LLM calls are spans using the OTel GenAI conventions (`gen_ai.request.model`,
  `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`) and increment a token/cost counter.
  Inside a factory run, each call also emits a `token_record.v1` to the cost ledger: counts only,
  never a cost, keyed by `run_id` and `call_id` (`03_InfrastructureZone/05_Cost.md` §5).
- Instrument through a shared wrapper (e.g. `traced(name, attrs, fn)`) — do not hand-roll spans
  inside business logic.
- A metric or span name is a contract like an exported interface: renaming one requires updating
  its dashboards and alerts in the same change.
- New metrics are added to `metrics/promql/MASTER_INDEX.md`.
- **The platform instruments itself.** CI and its runners are services too: runner bootstrap
  failures, queued-job age, and failed applies are metrics with alerts. A failure found by a person
  looking is a finding in itself: its record adds the missing signal.
- **Evidence is telemetry.** A verification result (conformance test, chaos experiment, golden
  task) counts only when it exists as a span, a structured log line with `trace_id`, and a metric,
  not only as a file or a screenshot.
- **Every failure and near miss gets an incident record** in the affected repo's `docs/incidents/`,
  in the post-mortem format (`00_UniversalStandards/03_Post_Mortem_Template.md`), with checkable
  evidence pointers (run IDs, log queries, trace IDs, PRs).
- **Reconcile CAPA context.** Use the [Skill Application intake](06_AgentZone/skills/skill-application/SKILL.md#context-acquisition) before creating or updating a finding. Start from the affected work, incident or control and look for related findings, recurring incidents, root causes and corrective actions. Reconcile against the journal, register and work tracker before creating a record. After an authorized change lands, refresh the authorized provider and verify that the record and its relevant relationships are retrievable.
- **Every finding is journaled.** A defect, a gap between a written rule and what runs, or a check
  shown to work gets a dated entry in the proof journal (`docs/POC_JOURNAL.md`), written as a
  compact post-mortem in CAPA form: rule, problem, detection, root cause, correction, preventive
  action, verification, evidence, and status. Entries are added, never rewritten. Each program
  increment's re-grade and case study read from it. When the notepad runs, the journal moves into
  its filing system as sealed records.
- **Every finding is ranked, timed, and tracked to closure** in the CAPA register
  (`docs/FINDINGS_REGISTER.json`, contract `findings_register.v2`): a category, a severity on the
  contract's written rubric, a due date, status, closure date, and verification. The register names
  its agent, and each row names the rules it breaks, the components it affects, its defect
  fingerprints and any earlier finding it recurs; CI resolves every reference against its source
  and rejects one that does not resolve. Remediation
  deadlines are mandatory: critical 7 days, high 30, medium 90, low 180 from the day it was found.
  CI refuses a later due date, and an overdue open finding warns on every pull request and fails
  a run made on request.
- **Control effectiveness is measured, not assumed.** Every run reports the share of control
  classes proven to fail on their defect, the share of findings recorded as caught by a control
  rather than a person (an attribution set by hand, not yet verified against evidence), open
  findings by severity, and days to close. A control counts as proven only with a designed-to-fail
  case.
- **Governance closes before production.** No production operation while any critical or high
  finding in the security or governance category is open: the register reports production
  readiness, and the deployment guard is to refuse a production deploy while it is false.

## Governance Rules

Governance comes before everything: the playbook defines the guardrails, Genesis enforces them per
cloud, and services are built inside them (rationale in
`00_UniversalStandards/08_Governance_Guardrails.md`; baseline in
`schemas/governance_baseline.v1.json`).

- Every cloud project and account lives in the governance hierarchy (Organization → folder or OU).
  A standalone project inherits no guardrails and is a finding.
- `GOV-*` guardrails are enforced by the cloud control plane (GCP org policies, AWS SCPs) and
  implemented **only** in Genesis, from the vendored baseline. A service repo never creates,
  changes, or excepts an org policy or SCP.
- Every new or changed guardrail is staged in dry run, then promoted to the target mode in the
  baseline through a reviewed change, and only on a cloud where it has reached
  `adversarially_verified` (real denied attempts through every known bypass path, the exception
  path, and the authorization boundary). Verified is not enforced: enforcement is live state Genesis
  observes, never a claim in the contract.
- The baseline is validated against `schemas/governance_baseline.v1.schema.json`; an invalid
  baseline is rejected, not repaired.
- A verification stage advances only on evidence with every signal the baseline's `evidence` block
  requires (span, log, metric). Governance incidents (a control that failed to deny, a drift event,
  an exception misused) get incident records like any other failure.
- Exceptions live in Genesis's reviewed exceptions file, at the narrowest scope, with an owner, a
  reason, and an expiry.
- Only Genesis's apply identity can change guardrails; Genesis merges need human approval.
- New services are vended by Genesis into the hierarchy, not hand-built.

## Reuse Rules

Say each thing once, in the right place (rationale in `00_UniversalStandards/09_Reuse_and_DRY.md`;
the reuse map is rig's `schemas/symbol_index.v1.json`).

- **Extract on the third copy, or the second for security code and contracts.** Prefer duplication
  over an abstraction that needs flags and special cases to fit its callers.
- **Two scopes.** `internal` = inside one declared boundary (TS package, Go module, Python package,
  Terraform module); `shared` = exported symbols in `packages/` or `schemas/`, or marked `@shared`.
  Undeclared or ambiguous is `internal`. Exported is not shared.
- **Never import another boundary's `internal` symbol.** Promotion to `shared` is its own reviewed
  change.
- **The reuse map is generated, never hand-written,** by rig on every merge. Agents get a slice of
  it, never the whole index, and never see another boundary's internals.
- **Contracts have one home:** the playbook's `schemas/`, vendored as `.playbook/schemas/`. A copy
  of a contract or an exact reuse of a string contract (metric, span, env var, label name) blocks.
- **Contracts evolve by version, never by edit.** Every payload carries its `schema_version`; a
  consumer refuses an unversioned or unsupported one before doing any work. A breaking change adds
  `.v2` beside `.v1`, both accepted for a stated deprecation window, and the central CI tests each
  producer's real output against every consumer's vendored schema.
- **Across languages, share the spec and test vectors, not code.**
- **DRY findings are fixed in the same PR** when deterministic (a clone, or a hash or signature
  match against the reuse map); the fix stays inside the PR's files.

## Autonomy Rules

A person leaves a process step only when the evidence shows the step is stable, capable, and better
without them (rationale in `00_UniversalStandards/10_Autonomy_by_Evidence.md`; policy in
`schemas/autonomy_policy.v1.json`). The long-term target is Six Sigma (3.4 defects per million);
current volume cannot demonstrate it, so promotion uses explicit interim targets that tighten as
volume grows.

- Autonomy is granted per process class, one level at a time (L0 manual to L4 unattended), through
  a reviewed change to the policy. It is never granted globally or by assumption.
- **Never automate a broken process:** a class must be in statistical control, meet its interim
  defect-rate target at 95% confidence, and (L3 and above) pass self-stop drills before promotion.
- **Measure the human before removing the human:** promotion past a human step needs evidence that
  the step is an unreliable gauge, adds no detection, is the bottleneck, or introduces defects. A
  human step that catches what machines miss stays.
- **Protected classes never exceed L2:** security, ethics, irreversible changes, and merges to
  staging and production. Membership is decided deterministically and fails closed.
- **Demotion is automatic:** an out-of-control signal, an incident traced to the class, or a failed
  self-stop drill drops the class one level, with an incident record.

## Security Rules

Security in depth: every layer assumes the one before it can fail (rationale and the `SEC-*`
policy list in `00_UniversalStandards/07_Security_In_Depth.md`).

- **Session lifetimes:** cloud credentials (human and workload) live 1 hour by default and at most;
  longer needs a reviewed exception. Sign-in sessions re-authenticate within 24 hours (AAL2; 8 hours
  by default), and within 12 hours for prod/admin access (AAL3, phishing-resistant MFA).
- **People:** SSO with MFA; no shared accounts; staging and prod merges need human approval,
  enforced by branch protection on the merge (no bypass, admins included) — not by a manual
  deploy button.
- **Workloads and agents:** short-lived federated identity only — never static keys or service
  account keys; trust policies pin repo, branch, and environment.
- **Assume an agent's environment will be read.** Wherever an agent or agent-written code runs, the
  environment holds only credentials that are short-lived, scoped to the task and revoked when the
  task no longer needs them. Anything with more authority stays outside and is used through a broker
  or a signing service (`00_UniversalStandards/07_Security_In_Depth.md` §5).
- **An agent is never a user.** The workforce directory (IAM Identity Center, Cloud Identity) is for
  people. Each agent gets its own role per cloud it calls, assumed through OIDC or a task role,
  scoped to its job, and carrying a permissions boundary that denies IAM changes, network changes,
  and deletes. An agent gets no role in a cloud it does not call.
- **Agents act on GitHub as their own GitHub Apps,** least privilege, installed on selected
  repositories only. An App's private key is held non-exportable in Cloud KMS; the agent signs its
  App token through KMS with its federated identity, every signature is audit-logged, and no one
  holds the key file (`06_AgentZone/01_Agent_Standards.md` §8).
- **Target design: agents hold no execution authority.** The agentic plane (orchestration, agents,
  their models and stores) runs in its own cloud account and holds no identity in the plane that
  runs CI, applies infrastructure, or deploys. Agents reach that plane only by opening pull
  requests (`ARCHITECTURE.md` §4a).
- **Agents cannot change their evaluator.** An agent's GitHub App has no `workflows` permission, and
  CODEOWNERS requires a human code owner on `.github/`, the gate pin, `.ci/quality.v1.json`, and
  `.ci/exceptions.v1.json`. Accounts that can change branch protection or App permissions are held
  to the standard of a cloud admin role.
- **Agents operate only in staging (QA) or prod, and change things only through DEV.** DEV is the
  development path: every change to code, infrastructure or configuration is a pull request. In
  either environment an agent writes operational data only and never modifies deployed code,
  infrastructure or configuration. The environment assignment, not the agent, decides permissions
  (`07_SoftwareFactory/01_Software_Factory.md` §5).
- **Pull-request gate runners hold no deploy authority.** They run agent-written code, so their
  identity has no deploy, apply, or secret access and is separate from the apply pipeline's.
- **CI least privilege:** workflows default to `permissions: contents: read` and grant more per
  job. Shared reusable workflows are reachable only by the owning user/org (never public), receive
  secrets explicitly (never `secrets: inherit`), and are pinned by callers to a full commit SHA.
- **In transit:** TLS 1.2+ on every connection; service-to-service traffic (including telemetry)
  is authenticated with mTLS or signed tokens; webhooks are signature-verified.
- **At rest:** storage is encrypted (customer-managed keys where classification requires) and
  public access is blocked by default; state buckets are encrypted, versioned, and access-logged.
- **Enforced as code:** `SEC-*` policies run on every plan; a failing policy blocks the change.
  Exceptions live in a reviewed policy file with an owner and an expiry.
- **New vulnerabilities in unchanged code are fixed automatically:** every factory repository has
  vulnerability alerts and Dependabot security updates on, so a newly published advisory opens a fix
  pull request that runs every gate. This complements the scanners, which catch vulnerabilities only
  when the code changes, and short-lived federated identity, which removes long-lived keys.
- **Gates block on critical only:** scanners block on CRITICAL severity or any CISA KEV entry;
  pass/fail checks (format, lint, type check) and `SEC-*` always block. One addition: the Policy
  Engine blocks a change that **introduces** a dependency vulnerability of moderate, high or
  unknown severity. Existing below-critical findings are counted on a dashboard, never shown in the
  pull request (see `00_UniversalStandards/07_Security_In_Depth.md`).

## Agent Rules

Rules for the Builder / Reviewer agents and any future agent in the control plane (rationale in
`06_AgentZone/01_Agent_Standards.md`).

- **Actors hold judgment; tools hold capability.** An agent (actor) holds the loop and the
  decisions; the things it calls (scanners, analysis, the IaC engine) are tools that take typed
  input and return typed output. A tool holds no loop, decides nothing about what to do next, and
  never applies. Dependencies point one way — actor → tool, never the reverse. Actor logic found
  inside a tool is moved up into the caller (a sanctioned refactor), not left in place.
- **The builder never authorizes its own release.** At scoping it may read the compliance criteria
  and dry-run its submission (advisory only); evaluation and release tokens come from the independent
  compliance authority, and the deploy boundary consumes each token once
  (`06_AgentZone/02_Compliance_Engine.md`).
- **Target design: the Builder and the Reviewer hand off through events.** `review.requested` and
  `review.completed` on the event backbone, with claim-checked objects kept as the triage history;
  the request is data, never the Reviewer's prompt. Not implemented yet; today the handoff is the
  pull request (`06_AgentZone/05_Review_Loop.md`).
- **Target design: every agent works through an injected notepad.** Each agent gets a folder per
  task; agents write only their own regions, tool results land read-only in the caller's folder,
  each push seals a read-only version named in the commit, and agents never read another agent's
  folder. Code stays in the repository. Not implemented yet (`06_AgentZone/07_Agent_Notepad.md`).
- **Work enters only as an approved spec.** The Builder starts from a `spec.approved` event on its
  queue, fetches the spec object, and verifies its digest; the approval names one exact spec
  version (`06_AgentZone/03_Software_Factory_Intake.md`).
- **Consult Kappa before deciding.** After intake and before diagnosing, choosing an approach, or
  writing a test or code, the Builder retrieves what its own journal and register know about the
  work: `tests/journal/kappa.py slice` selects every finding open in the component it changes, every
  finding there that shares a rule it touches, every finding anywhere that shares a fingerprint, and
  the findings those recur, are recurred by, or name as their cause. It then commits a learning
  record (`schemas/kappa_learning.v1.schema.json`, as `.kappa/<ticket>.json`) before any other change
  of the work: a disposition for each finding, how any prior correction it reuses was re-checked
  against the current code, the lessons, and what it could not establish; `none_found` when nothing
  applies. The slice and the record are the diagnosis prompt's context. History informs the
  diagnosis; it never overrides a gate, a required check, or current evidence. CI recomputes the
  slice from the base branch and refuses a record that omits a selected finding, was made against
  other Kappa, or was committed after the work began; Kappa unavailable fails closed. This proves the
  history was addressed first, not that the reasoning was sound. Enforced on Playbook pull requests
  (`.github/workflows/journal.yml`); the central gates follow (KAN-60).
- **Plan, never apply.** Agents may run `terragrunt plan` / `validate` only. `apply` runs in a
  separate post-merge pipeline with its own scoped identity and is never exposed as an agent tool.
- **Schemas at every boundary.** Agent inputs, outputs, and tool arguments are defined as
  versioned JSON Schemas (`<name>.v<N>`) and validated at runtime; invalid payloads are rejected,
  not repaired.
- **Sandboxed tools.** File tools resolve paths inside a sandbox root and reject traversal;
  write tools restrict file extensions (e.g. `.hcl`, `.tf`). Shell tools are allow-listed commands,
  never free-form.
- **Bounded loops.** Every agent loop is a Governor: a configurable max attempt count, a **token
  budget per change**, a timeout / `AbortSignal` per tool and model call, and a terminal `gave_up`
  status. PR review rounds end at no blocking findings, **round 4**, or a **stalled** round (no
  finding fingerprints resolved) or **oscillating** round (a resolved fingerprint reintroduced),
  then escalate to a human. Only blocking findings and deterministic DRY findings start a round.
  Round 4 is headroom: the expected outcome is 3 rounds or fewer (`review_loop_rounds` p90 ≤ 3).
- **One budget per ticket, computed, never reported.** Every agent and attempt on a ticket draws
  from one budget. Spend is computed from per-call token records and a versioned price table, never
  from an agent's own estimate. At 80% the ticket is flagged; at 100% no new model call is made and
  the ticket moves to Blocked. Only the owner raises a budget.
- **Work inside the bench's folder.** A repository is cloned into its bench folder and a worktree
  is created in that bench's `worktrees/`, never at the workspace root; checkouts move only with
  `git worktree move` or `git worktree repair` (`07_SoftwareFactory/01_Software_Factory.md` §2a).
- **Fixers fix one finding, inside their scope.** A CRAP fixer changes production code only, a
  mutation fixer tests only, enforced by CI on changed paths. Each finding gets 3 attempts, counted
  by the board, never by an agent; then the Builder; then Blocked. Retries get the failure delta and
  the sealed notepad page, not the whole context. Only a person rules a mutant equivalent.
- **Classify build failures before fixing.** rig classifies each failure
  (`build_failure.v1`); only `code` and `config` failures reach the Builder. `infra` and `unknown`
  go to a human, `flaky` gets one rerun, `mechanical` gets a deterministic auto-fix.
- **Evidence is requested, never fetched by the model.** Models emit declarative
  `evidence_request.v1` (`symbol_context`, or `run_tests` on symbols, never commands); code
  validates and fulfils them. At most 2 model calls and 1 evidence round per review unit.
- **Lenses, not extra agents.** Reuse, security, and architecture are Reviewer lenses. Deterministic security
  tools block; the security lens escalates to required human approval and never blocks by itself.
- **Gates before PRs.** The Builder opens a PR only after the no-op, scope, duplicate, and
  rig-scan gates pass (plus self-review when enabled).
- **AI review advises; humans approve.** Merges to staging and prod require human approval.
  Auto-merge is limited to process classes promoted to L3 or above under Autonomy Rules, never to
  a protected class. Agents author changes under their own App identities, never the person's;
  the Reviewer never submits an approval, and `main` requires the person's code-owner review.
- **The one class at L3 today is `dependency_patch`** (`schemas/autonomy_policy.v1.json`). The shared
  `dependabot-auto-merge.yml` turns on GitHub auto-merge only for a Dependabot pull request that changes
  only dependency manifests and lockfiles with patch or minor updates, and only when `main` requires
  status checks, since without them GitHub merges at once. GitHub Actions bumps, playbook changes and
  major updates stay with the owner.
- **Third-party coding agents are allowed only behind the same invariant.** A platform-external
  agent (e.g. GitHub Copilot) may **propose** — open a PR, push to a PR branch — but its output
  passes the same deterministic gates and the same human-approved merge, and never bypasses them.
  Branch protection is what enforces this for every agent, ours and theirs alike.
- **Additive-only agents add controls, never weaken them.** An agent listed in
  `schemas/additive_only_policy.v1.json` (an R&D agent such as GitHub Copilot) may propose new CI
  capabilities, gates and skills. Under a protected path (CI, quality floors, skills, contracts,
  agent rules), its pull request may add lines and files. It may not remove or change an existing
  line, delete or rename a file, or add a line that switches a control off. The check
  `tests/contracts/additive_only_reference.py` decides from the diff, never from the agent's
  description, and fails closed. The agent never approves, merges, promotes or activates its own
  change, and the policy file changes only through a reviewed change with a human code owner.
- **Model weight is a ladder, not a tier.** Rules, then a complexity assessor, produce a continuous
  difficulty score that selects the cheapest model that fits (config-driven rungs); the fail-closed
  ceiling forces the top rung. Spend compute proportional to difficulty
  (`06_AgentZone/01_Agent_Standards.md` §6).
- **The complexity assessor answers complexity, never routing.** It reads rig's `features.v1` (never
  raw code) and judges the change; policy code maps its answers to the rung, the lenses, and whether
  evidence may be fetched.
- **Spend tokens only where code cannot decide.** Rules run before any router or model; a model
  step stays only if its metrics show it improves outcomes.
- **Models are injected.** Agents depend on a provider-agnostic model interface; the provider and
  model come from configuration. Every configured model setting must reach the call.
- **Prompts are versioned files.** Untrusted input is delimited and treated as data; outputs that
  code consumes are schema-validated; the context window is set explicitly.
- **Agents never notify people directly.** They set PR labels; a notification service routes them
  (`06_AgentZone/01_Agent_Standards.md` §8).
- **Fail closed.** Routing or risk classification that is unknown, malformed, or below the
  confidence threshold resolves to the highest-scrutiny path. Changes touching IAM or state
  (`moved` blocks, replacements, deletes) always take the highest-scrutiny path, decided from the
  `plan` JSON — not from model output.
- **No secrets in context.** Credentials never enter prompts, tool outputs, logs, or span
  attributes. Cloud access uses short-lived federated identity (OIDC / Workload Identity
  Federation), never static keys.
- **Deterministic gates first.** A model's verdict never overrides a failing CLI gate
  (`tflint`, `checkov`, no-destroy check).
- **Agents produce claims, never evidence.** Authoritative evidence is signed by the CI attester's
  identity; anything an agent reports about its own work stays `CLAIMED`, however it is repeated or
  forwarded. An inbound webhook is acted on only after its signature is verified and its result is
  re-read from the source. A merge is approved on the diff and the signed evidence, never on the
  agent's summary.
- **Target design: the adaptive harness weighs evidence, never authorizes**
  (`06_AgentZone/09_Adaptive_Harness.md`, proposed). An agent's harness picks its next bounded step
  from organizational knowledge, the reliability states of the services involved and of itself
  (GREEN, RED or UNKNOWN, from existing SLO burn rates), the Policy Engine's decision, and its
  governance state. A deterministic decision table picks the action class; a model only proposes
  within it. Its vocabulary has no action that approves, merges, deploys, grants or edits policy.
  UNKNOWN never becomes GREEN, missing quality evidence never passes, and an empty input is never
  healthy. Every decision is a sealed `harness_decision.v1`.
- **Target design: long-term memory learns only from attributed, verified evidence.** The retrieval
  index holds `knowledge_record.v1` pointers to sealed records. Semantic similarity finds
  candidates but never establishes trust. Confidence falls only on a defect attributed through a
  recorded chain, transient failures are never promoted, and a practice exists only when a person
  approves it in a reviewed playbook change. No numeric retrieval weight is used before it is
  calibrated.
- **Target design: the CAPA record is a graph, and its risk weights steer nothing until calibrated**
  (`06_AgentZone/10_CAPA_Graph_and_Risk_Weighted_Learning.md`, proposed). The journal and register
  are projected, never edited, into a property graph whose snapshot is rebuilt deterministically and
  sealed. Each rule, defect pattern and component gets a risk weight W(N) from severity, recurrence,
  centrality and temporal decay; it is reported, and used for nothing until calibrated. Fine-tuning
  stays closed until decided as a protected change; when open, an agent trains only on verified
  corrections of its own mistakes, never on claims, transient failures or its evaluator's files, and
  a tuned model ships only as a human-approved ladder change after its golden tasks pass.
- **Target design: Rotor orders every input, and changes a reading only where it wins**
  (`06_AgentZone/11_Cyclic_Tri_Pass_Reading.md`, proposed). Rotor sits in the harness boundary in
  front of every agent's input, the session agent's included, and passes input through unchanged
  until a stage is promoted; the Policy Engine has no model and is never in scope. Chunks follow
  symbol, heading or event boundaries; three segments rotate so each chunk is first, middle and last
  exactly once, and pass 1 is the true order. Every finding cites a chunk and lines, and a citation
  that does not resolve is rejected. A stage is promoted only when it beats single linear reading on
  its golden tasks' worst-decile recall and no cheaper way of reading (restated instructions,
  per-unit map-reduce, chunk-aligned windows that end on their focus, or a size-routed hybrid whose
  thresholds are fixed before the run) matches it, in a reviewed change. Rotor reads and never
  decides: when it is down, input passes unchanged with a visible warning, while the action gate at
  the same boundary fails closed.
- **Golden tasks.** Each agent keeps a fixed set of golden tasks (including at least one
  designed-to-fail task) that must pass before a change to its prompt, tools, or model ships.

## Local Validation Commands

Run the relevant commands before calling IaC or Node/TypeScript work complete:

| Command | Purpose |
| :--- | :--- |
| `terragrunt hcl fmt` | Format all HCL files |
| `terragrunt validate` | Validate HCL syntax and module wiring |
| `tflint` | Lint Terraform for provider-specific errors and conventions |
| `terragrunt plan` | Verify the intended infrastructure diff |
| `terragrunt show -json <planfile> \| jq ...` | No-destroy / no-replace gate on the plan JSON |
| `checkov` | Static security/compliance scan of IaC |
| `tsc --noEmit` | Strict type check |
| `npm test` | Run the Node/TypeScript test suite (incl. telemetry and golden-task tests) |
| `markdownlint "**/*.md"` | Lint playbook docs (mirrors the CI workflow) |
