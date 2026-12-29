# Proof-of-Concept Journal

*What applying the playbook actually found, in the order it was found, each written up as a
compact post-mortem.*

This journal is the factory's working record of proof. Each entry is a finding the playbook's rules
surfaced in real work: a defect, a gap between a written rule and what runs, or a check shown to
work. It feeds each program increment's re-grade (`docs/PROGRAM_INCREMENTS.md`) and the case study.

## Three Roles, One Document

The journal is one living document with three functions. Each is for a different reader, and all
three feed the same loop: the playbook sets a standard, work tests it, the journal records what
happened, and what it records changes the standard, the controls, and the next piece of work.

| Role | Status | For | What it gives them | How they read it |
| :--- | :--- | :--- | :--- | :--- |
| **Engineering artifact** | **In use** | Engineers and reviewers | The chronological, evidence-linked history of findings, corrections, verification, and unresolved work, so the project's actual state does not have to be rebuilt from Git history | The entries in order; the [CAPA register](FINDINGS_REGISTER.json) for what is open, its severity, and its deadline |
| **Learning resource** | Designed, not yet wired | People learning the craft, through a learning system | Engineering experience turned into causal knowledge: what failed, why, how it was detected, how the fix was verified, and what now prevents it | Each entry's CAPA fields as a lesson; the register's category and severity to group and order lessons |
| **Feedback mechanism** | **In use** by the Builder; enforced on Playbook pull requests | The factory's agents and future engineering decisions | Prior experience to weigh against the playbook's standards and the current evidence, so the variance between what a rule says, what happened before, and what is happening now is visible | The register as structured data (category, severity, status, residual); the entries it points to, as the reasoning behind each row |

**Status, honestly (2026-11-17, KAN-112):** two of the three roles are served, and the factory
now learns from its own work. The engineering artifact is in use. The feedback mechanism is wired
for the Builder: before it diagnoses, it takes a slice of its own journal and register with
`tests/journal/kappa.py slice`, never the whole of either (`AGENTS.md` → Reuse Rules), and commits a
learning record that disposes of every finding the slice selects, before any other change. CI
recomputes the slice from the base branch and refuses a record that leaves a finding out, was made
against other Kappa, or came after the work (`AGENTS.md` → Agent Rules, Playbook #107, KAN-60). The
limits: the check runs only on Playbook pull requests until the central gates carry it (KAN-60), no
harness stage runs it yet (KAN-91), each agent reads only its own journal, and the check proves the
history was addressed first, not that the reasoning was sound. The learning resource is still
designed, not wired: no learning system reads the journal yet. The structure is ready for all
three: CAPA fields in every entry (not yet checked, F-0030), and a register with the same rows as
machine-readable data.

## Format: CAPA

Every entry follows **CAPA** (Corrective and Preventive Action), the quality-management form of a
post-mortem: fixing the instance is not enough; the cause is found and the recurrence prevented.

| Field | Answers |
| :--- | :--- |
| **Rule** | Which playbook rule applied |
| **Problem** | What was wrong, and its impact |
| **Detection** | How it was found, and whether a control or a person found it |
| **Root cause** | Why it happened, not just what broke |
| **Correction** | The immediate fix to this instance |
| **Preventive action** | What stops it happening again: a check, a signal, or a rule |
| **Verification** | Proof that the correction and the preventive action work |
| **Evidence** | Pull requests, commits, workflow runs, reports, incident records |
| **Status** | Open, fixed, or proven |

A failure also gets a full post-mortem in the affected repository's `docs/incidents/`
(`00_UniversalStandards/03_Post_Mortem_Template.md`); its entry here is the compact CAPA that points
to it. Entries are added, never rewritten; a later entry corrects an earlier one. (On 2026-10-29
the first seven entries were restated in this format; their facts did not change.)

This file is the journal until the notepad runs (`06_AgentZone/07_Agent_Notepad.md`); then the
journal moves into the notepad's filing system, where each entry is a sealed, hash-chained record.

## The CAPA register: risk, deadlines, and closure

The journal is the immutable record; the **[CAPA register](FINDINGS_REGISTER.json)** is each
finding's living status: one row per entry, with its category, severity, due date, status, closure
date, verification, and the references the CAPA graph reads: rules, components, fingerprints,
and recurrences (contract `schemas/findings_register.v2.schema.json`). CI checks both on
every pull request and every day.

| Severity | Means | Deadline |
| :--- | :--- | :--- |
| **Critical** | An exploitable security exposure, or a control that admits what it must refuse | 7 days |
| **High** | A control that silently does not run or checks nothing, or a governance gap that removes a guardrail | 30 days |
| **Medium** | A defect or a missing proof, with a working control around it | 90 days |
| **Low** | Maintainability or reuse | 180 days |

- **Deadlines are mandatory.** A due date past its severity's deadline is refused, and an open
  finding past its due date fails the daily run.
- **Control effectiveness is measured.** Every run's summary reports the share of control classes
  proven to fail on their defect, the share of findings recorded as caught by a control rather than
  a person (the register's `detected_by`, set by hand for each finding, not derived from evidence),
  open findings by severity, and days to close.
- **Governance closes before production.** Production readiness is false while any critical or
  high security or governance finding is open; no production operation until it is true.

The register was introduced on 2026-10-29. Findings F-0001 to F-0016 were ranked then,
retroactively: each deadline counts from the day the finding was originally recorded, and their
journal entries are unchanged.

---

## 2026-10-28: The prototype never produced any audio

- **Rule:** a refactor proves it changed no behavior before it changes any (the narration job's
  Phase 1 exit check: same audio).
- **Problem:** the text-to-speech prototype had never written an MP3 for any slide, and nothing
  said so.
- **Detection:** the equivalence check, run on the prototype and the refactored pipeline: both
  failed every slide in the same way.
- **Root cause:** the `vctk/vits` model is multi-speaker and refuses a request without a speaker.
  Each failure was caught per slide and the job still exited 0, so a run that produced nothing
  looked like a success.
- **Correction:** a default speaker.
- **Preventive action:** exit codes are now the contract (1 when any slide fails, 2 when the job
  cannot start), and the equivalence check compares decoded audio and MP3 bytes for every slide,
  applying the same one-line fix to a copy of the verbatim prototype.
- **Verification:** the Phase 1 exit check passes; 7 unit tests at the time, 25 later.
- **Evidence:** coqui-tts `fd4d39c`, `57e51ba`; `reports/phase1-equivalence-20261028T061544Z.json`.
- **Status:** fixed.

## 2026-10-28: A model loader that writes broke on a read-only root

- **Rule:** containers are stateless with a read-only root filesystem (`AGENTS.md` → Container
  Rules).
- **Problem:** the job crashed when run as the cloud will run it.
- **Detection:** the hardened run script: read-only root, no network, no capabilities.
- **Root cause:** loading the model by name goes through a manager that rewrites `config.json` on
  every load. The job had only ever run with a writable filesystem.
- **Correction:** the model loads by path from the image.
- **Preventive action:** the job is always run hardened (`scripts/run.sh`), the same way locally and
  in the cloud.
- **Verification:** hardened run: 4 of 4 slides saved, exit 0; a rerun skips all 4.
- **Evidence:** coqui-tts `57e51ba`.
- **Status:** fixed.

## 2026-10-28: A CRITICAL CVE in the speech engine's runtime

- **Rule:** CRITICAL or CISA KEV blocks (`AGENTS.md` → Security Rules).
- **Problem:** CVE-2025-32434, code execution through `torch.load`, in the shipped torch 2.4.1.
- **Detection:** Trivy on the runtime image.
- **Root cause:** the pin predated the fix, and the central gate scanned only the repository's
  files, not the built image, where the engine actually lives.
- **Correction:** torch 2.6.0.
- **Preventive action:** the image is scanned on every pull request (first in the repository's own
  CI, now in the central gate's image job).
- **Verification:** Trivy no longer reports it. The new numerics change the audio bytes, so
  equivalence is held where it matters: the prototype and the pipeline on the same torch still
  match exactly.
- **Evidence:** coqui-tts `4ce148f`; `reports/phase1-equivalence-20261028T080820Z.json`.
- **Status:** fixed.

## 2026-10-28: The license gate found no licenses

- **Rule:** licenses are checked against a reviewed policy (`AGENTS.md` → Supply Chain Rules);
  verified means run.
- **Problem:** the new license gate would have passed every repository while checking nothing:
  against a TypeScript repository it found 19 "packages", none of them the npm dependencies.
- **Detection:** running the gate against a real repository before merging it.
- **Root cause:** a directory scan reads lockfiles and manifests by default, and they carry no
  license metadata; the 19 were GitHub Actions and Go modules vendored inside `node_modules`.
- **Correction:** each stack scans what it actually installed (an installed-package cataloger per
  stack).
- **Preventive action:** a gate check counts only after it has run on real repositories and on a
  designed-to-fail case (a denied-license fixture).
- **Verification:** agent-notepad: 130 packages, every one with a license; compliance-authority: 33,
  with no vendored noise.
- **Evidence:** sovereign-vpc-gcp #31, `e323a06`.
- **Status:** fixed.

## 2026-10-28: The license gate carried a copy of the contract

- **Rule:** contracts have one home; a second copy of contract logic is forbidden (`AGENTS.md` →
  Reuse Rules).
- **Problem:** the gate re-implemented the playbook's reference license evaluator inline, so two
  implementations could drift apart.
- **Detection:** review of the new gate.
- **Root cause:** copying was the quick way to get the evaluator into the gate; nothing flagged it.
- **Correction:** the gate fetches the playbook's evaluator at a pinned commit and imports it.
- **Preventive action:** the contract's test vectors are replayed on every run before any verdict
  counts, so an evaluator that disagrees with its own contract stops the gate.
- **Verification:** the same verdicts on agent-notepad; the denied-license fixture still blocks.
- **Evidence:** sovereign-vpc-gcp #31, `8a6a506`.
- **Status:** fixed.

## 2026-10-28: Telemetry code copied across services

- **Rule:** extract on the third copy (`AGENTS.md` → Reuse Rules).
- **Problem:** the TypeScript telemetry setup exists in three services (Builder, Reviewer,
  notepad); the Python setup is in two, and a third would follow.
- **Detection:** review.
- **Root cause:** each service set up telemetry before there was a home for shared packages.
- **Correction:** none yet.
- **Preventive action:** decide where shared packages live, then extract.
- **Verification:** pending.
- **Status:** open.

## 2026-10-28: An image scan that ran out of disk passed for the expected CVE block

- **Rule:** read every red check's log (`AGENTS.md` → CI Rules).
- **Problem:** for 16 hours the image was not scanned at all, and nobody knew.
- **Detection:** a person reading the log of a check everyone expected to be red.
- **Root cause:** the job needs about 11 GB at its peak and a hosted runner starts with 13 GB free,
  with the test image and build cache still on disk. The failed check carried no reason, and the
  pull request had predicted a red check, so the real failure looked like the expected one.
- **Correction:** delete unused toolchains and prune before the scan.
- **Preventive action:** every central gate job starts with a need-based disk preflight and reports
  its low point, warning under 5 GB; every red check's log is read.
- **Verification:** run 40808933067 measured the need (low point 21 GB); the preflight's cases pass
  on a real runner, including one that must fail.
- **Evidence:** coqui-tts INC-001; runs 40656484883, 40808933067; sovereign-vpc-gcp #35.
- **Status:** fixed and measured.

## 2026-10-28: The central gate type-checked tests before installing pytest

- **Rule:** the factory tests itself; a skipped job is not a pass (`AGENTS.md` → CI Rules).
- **Problem:** any Python repository whose pytest is not a runtime dependency failed the gate; the
  fix then merged before its code path had run anywhere.
- **Detection:** a consumer's red gate (coqui-tts #1).
- **Root cause:** step order: mypy ran before the test step installed pytest. The two other Python
  repositories listed pytest as a runtime dependency, which hid it. The factory repository has no
  Python, so its own gate skipped the changed job, and a skipped job looked like a pass.
- **Correction:** pytest is installed before lint (sovereign-vpc-gcp #32).
- **Preventive action:** a Python fixture, run by a self-test in both job layouts on every gate
  change (sovereign-vpc-gcp #33).
- **Verification:** the fixture fails on the old gate (run 40808542665) and passes on the fixed one
  (run 40808502279).
- **Evidence:** sovereign-vpc-gcp INC-007.
- **Status:** fixed; the fixture proves it.

## 2026-10-29: A CRITICAL CVE removed at its source, not excepted

- **Rule:** an image finding is fixed at its source, never excepted (`AGENTS.md` → Container Rules).
- **Problem:** CVE-2026-6653 (libxml2, CRITICAL, no Debian fix) blocked the image.
- **Detection:** the image scan. A time-boxed exception was written first, then rejected as a
  workaround.
- **Root cause:** Debian's ffmpeg links about 60 optional libraries, libxml2 among them; the job
  uses only WAV, MP3, and LAME.
- **Correction:** a minimal ffmpeg built from the pinned upstream source.
- **Preventive action:** a daily check that fails when Debian's security release moves past the
  version the source build matches (scanners cannot see a source build); image findings take no
  exceptions.
- **Verification:** all 16 MP3s byte-identical to the Debian build; image findings 749 → 214,
  CRITICAL 1 → 0.
- **Evidence:** coqui-tts #1, #2; `reports/phase1-equivalence-20261029T022705Z.json`.
- **Status:** fixed.

## 2026-10-29: The central gate's checks proven to fail

- **Rule:** each check is shown to fail on the defect it guards against before it counts.
- **Problem:** a check that has never failed may not be checking anything.
- **Detection:** the INC-007 review.
- **Root cause:** checks were shown to pass, never to fail.
- **Correction:** throwaway pull requests that reintroduce each defect.
- **Preventive action:** the rule above, in `AGENTS.md` → CI Rules, and the self-test on every gate
  change.
- **Verification:** the pre-fix gate fails the Python fixture (sovereign-vpc-gcp #34); a CRITICAL
  base image fails the image scan (#37); the disk preflight's unmeetable need fails on a real
  runner (#35).
- **Status:** proven.

## 2026-10-29: A public repository could not call the private gate

- **Rule:** every repository calls the central gate by full commit SHA (`AGENTS.md` → CI Rules).
- **Problem:** Genesis had no gate at all: its gate run failed to start.
- **Detection:** the run's "workflow file issue" on Genesis #3.
- **Root cause:** a public repository cannot call a private reusable workflow, and the factory's
  repositories had mixed visibility. The caller also pinned `@main`, and nothing checked pins.
- **Correction:** Genesis made private; its caller pinned to a full SHA.
- **Preventive action:** one visibility for the whole factory (private), the playbook alone public.
- **Verification:** the gate now runs on Genesis. It is red on legacy code, which the agent loop
  takes to green as the first real workload.
- **Evidence:** Genesis #3.
- **Status:** fixed.

## 2026-10-29: A cloud project outside the organization

- **Rule:** every cloud project lives in the governance hierarchy; a standalone project is a
  finding (`AGENTS.md` → Governance Rules).
- **Problem:** the project that holds the CI runners and their state has no parent organization,
  so no organization policy applies to it.
- **Detection:** checking where the registry could live.
- **Root cause:** the project predates the organization, and nothing lists projects outside it.
- **Correction:** none yet.
- **Preventive action:** new infrastructure goes into projects Genesis vends inside the
  organization; a check that lists projects without a parent.
- **Verification:** pending.
- **Status:** open.

## 2026-10-29: A long-lived administrator key on a standalone AWS account

- **Rule:** SSO with MFA, never static keys (`AGENTS.md` → Security Rules); every account lives in
  the governance hierarchy.
- **Problem:** the workstation's AWS profile used an IAM user's access key, about eleven months
  old, with administrator access and no MFA, on an account in no organization.
- **Detection:** a coding assistant checking the toolchain's identity before the first live-agent
  run; no control reported it.
- **Root cause:** the move to single sign-on was started but not finished, and nothing checks
  identities against the rule.
- **Correction:** none yet; the actions are the owner's.
- **Preventive action:** AWS Config rules for key age, MFA, and unused credentials, routed as
  alerts; the governance baseline once the account is in the organization.
- **Verification:** pending.
- **Evidence:** INC-002.
- **Status:** open.

## 2026-10-29: The journal's append-only rule was not enforced

- **Rule:** every finding is journaled, and entries are added, never rewritten (`AGENTS.md` →
  Observability Rules).
- **Problem:** the rule was a sentence. Any pull request could edit, delete, or reorder entries, and
  nothing would notice.
- **Detection:** an external review of the journal.
- **Root cause:** the rule was written before any check for it existed, and the notepad's sealed
  records, which would enforce it, are not running yet.
- **Correction:** a check that compares the journal before and after every change: base entries
  must stay byte for byte, in order, and new ones may only follow them
  (`tests/journal/journal_append_only.py`).
- **Preventive action:** it runs on every pull request and every push to `main`, in a Python image
  pinned by digest (`.github/workflows/journal.yml`), with a fixture for each allowed and each
  forbidden change.
- **Verification:** 14 tests pass; a checker broken to allow everything fails 6 of them; the real
  journal passes against itself and this entry's own pull request passes it (run 40904223442),
  while a pull request that edits an existing entry fails with `entry edited` (#43, run
  40904315387).
- **Limitation:** this enforces the rule for changes that go through pull requests. It does not make
  the journal immutable: anyone who can bypass branch protection or edit the workflow can still
  rewrite history, and until branch protection is on, a direct push is only detected (the run on
  `main` turns red), not prevented. Immutability waits for the notepad's hash-chained records.
- **Evidence:** `.github/workflows/journal.yml`, `tests/journal/`.
- **Status:** enforced on pull requests; immutability open.

## 2026-10-29: The source-built ffmpeg is watched by version only

- **Rule:** a component built from source is invisible to scanners, so it is pinned by checksum and
  tracked against its upstream security channel (`AGENTS.md` → Supply Chain Rules).
- **Problem:** the daily check compares the version with Debian's security release, and nothing
  else. It would miss an advisory against FFmpeg 7.1.5 that Debian has not shipped, a change in our
  build configuration, and the built binary itself. The 16 byte-identical MP3s prove the output is
  equivalent for those inputs, not that the build is equally secure.
- **Detection:** an external review.
- **Root cause:** the check was designed to replace Debian's package tracking, and Debian's version
  is only one signal of it.
- **Correction:** none yet.
- **Preventive action:** the daily run also looks up advisories for FFmpeg at the pinned version,
  and CI records and verifies the build's configure flags and the binary's checksum.
- **Verification:** pending.
- **Evidence:** coqui-tts `.github/workflows/ffmpeg-current.yml`, `749889f`.
- **Status:** open.

## 2026-10-29: INC-002's prevention was only an alert

- **Rule:** a preventive action prevents; detection alone is not prevention (CAPA). Never static
  keys (`AGENTS.md` → Security Rules).
- **Problem:** INC-002's preventive action was a set of AWS Config rules. They report a long-lived
  key; they neither remove it nor limit what it can do.
- **Detection:** an external review.
- **Root cause:** the prevention was written as detection.
- **Correction:** INC-002 now names enforcement: once the account is in an organization, a service
  control policy that denies creating IAM users and access keys, with one documented break-glass
  path; the Config rules stay, as detection.
- **Preventive action:** each preventive action in an incident record states whether it prevents
  or detects.
- **Verification:** pending; the organization does not exist yet.
- **Evidence:** INC-002.
- **Status:** open.

## 2026-10-29: Findings had no risk ranking or deadline

- **Rule:** a finding is closed by verified correction and prevention (CAPA); regulated quality
  systems also require risk ranking, remediation timelines, measured control effectiveness, and
  governance closure before production.
- **Problem:** six findings were open with no severity and no deadline, nothing measured whether
  the controls work, and nothing stopped production operation with a critical finding open.
- **Detection:** an external review placing the journal against regulated-industry practice.
- **Root cause:** the CAPA format recorded each finding's content but not its risk or its time, and
  the journal, being append-only, cannot carry a status that changes.
- **Correction:** the CAPA register (`docs/FINDINGS_REGISTER.json`, contract
  `findings_register.v1`): one row per journal entry, with a category, a severity on a written
  rubric, a due date, status, closure, and verification, plus the gate's control classes and
  whether each is proven.
- **Preventive action:** CI checks that every journal entry has a row and every due date is within
  its severity's deadline (critical 7 days, high 30, medium 90, low 180); an overdue open finding
  warns on pull requests and fails the daily run; every run reports the control-effectiveness
  metrics and production readiness, which is false while any critical or high security or
  governance finding is open.
- **Verification:** 29 tests pass, and four broken versions of the rules (no deadline check,
  always ready, overdue never fails, no row check) each fail them; the contract tests pass with
  the toolchain's pins. CI run 40905982806 reports 17 findings, 6 open, 5 of 13 control classes
  proven, 6 of 17 findings caught by a control, and production ready: no (the AWS key, the cloud
  project, INC-002's prevention). The daily failure on an overdue finding is proven by test, not
  yet by a real overdue run.
- **Evidence:** `docs/FINDINGS_REGISTER.json`, `tests/journal/register.py`,
  `schemas/findings_register.v1.schema.json`.
- **Status:** fixed.

## 2026-10-29: The journal's controls run on main, and earlier findings were ranked

- **Rule:** a control counts only when it is enforced and running on `main` (`docs/PROGRAM_INCREMENTS.md`).
- **Problem:** the append-only check and the CAPA register had passed only on their own pull
  requests, and the 16 findings recorded before the register existed had no severity or deadline.
- **Detection:** merging them (#42, #44) and checking the runs on `main`.
- **Root cause:** a control proven on a pull request is not yet a control on `main`, and the
  register postdated the findings it tracks.
- **Correction:** #42, #44, and #38 merged; findings F-0001 to F-0016 ranked retroactively in the
  register, each deadline counted from the day the finding was originally recorded. Their journal
  entries are unchanged, as the append-only rule requires.
- **Preventive action:** every push to `main` runs the journal check and the register check, and
  the register check runs daily.
- **Verification:** on `main`, the journal check passed at `f2d8897` (run 40906894231); the journal
  and register checks at `c256d28` (run 40907358453) and the contract tests (run 40907358223);
  and at `4c7d901` (run 40907978656): 17 entries kept, 5 findings open, 5 of 13 control classes
  proven, production ready: no.
- **Evidence:** #42, #44, #38; the runs above.
- **Status:** proven.

## 2026-10-29: The control-catch metric measures a recorded attribution

- **Rule:** a claim counts only as far as its evidence goes: the playbook's principle that a rule
  counts only when it is enforced and running (`docs/PROGRAM_INCREMENTS.md`), applied to a metric.
- **Problem:** the register reports the share of findings "caught by a control rather than a
  person" (6 of 18 on `main`). That number counts the register's `detected_by` field, which is set
  by hand for each finding; nothing checks it against the entry's detection evidence. It measures
  recorded attribution, not verified detection effectiveness.
- **Detection:** review of PR #46's wording before merge.
- **Root cause:** the metric was defined from a field that is easy to record and hard to verify,
  and the wording described what the field means rather than how it is set.
- **Correction:** the README and the journal's preamble now say the share is "recorded as caught by
  a control", an attribution recorded by hand (#46, `f7f9410`); the run summary's label says the
  same; F-0017's register row carries the limitation as a residual. F-0017's own entry keeps its original wording, as the append-only rule
  requires.
- **Preventive action (planned, not implemented):** a finding attributed to a control will have to
  name the control (its id in the register's control list), the run that reported it, and the line
  in that run's output that reports this defect. The register check will look the run up and refuse
  the attribution unless that run failed in that control's job and its output contains the line.
  Even then, it shows that the control reported this defect in that run, not that the control
  catches every instance; that is what each control's designed-to-fail proof is for. Until this is
  implemented and tested, the share stays labelled as an unverified attribution.
- **Verification:** pending: the preventive action, once implemented, needs a case that must fail
  (a control attribution with no run, or with a run that did not fail) and one that must pass.
- **Evidence:** #46; the register check's output on `main`.
- **Status:** open until the preventive action is implemented and that verification passes.

## 2026-11-03: The planned key guardrail would not have reached the account it guards

- **Rule:** a preventive action prevents (CAPA), and a guardrail counts only when it is shown to
  fail on its defect (`AGENTS.md` → CI Rules); every account lives in the governance hierarchy.
- **Problem:** INC-002's enforcement was planned as a service control policy denying IAM users and
  access keys. Turning on the sign-in directory made the only AWS account the organization's
  management account, and service control policies never apply to a management account. The
  planned guardrail would have been attached, looked right, and denied nothing.
- **Detection:** reviewing the plan while closing F-0013, before the policy was written.
- **Root cause:** the plan assumed the guarded account would be a member account; the playbook's
  hierarchy did not say where the management account sits or what guards it.
- **Correction:** the owner's permission set now carries an explicit deny on creating users, access
  keys and console passwords, and on re-activating a key. Shown to fail: creating a user returned
  `AccessDenied` (explicit deny in an identity-based policy).
- **Preventive action:** the governance standard now says the management account runs nothing and,
  until a member account is vended, is guarded by permission sets
  (`00_UniversalStandards/08_Governance_Guardrails.md` §3); people sign in through the directory and
  never have IAM users (`03_InfrastructureZone/01b_AWS_Specifics.md`). Workloads move to a vended
  member account, where the service control policy does apply (F-0016).
- **Verification:** the `AccessDenied` result above, 2026-11-03; the service control policy itself
  is proven when the member account exists.
- **Evidence:** the permission set's inline policy; the denied `iam:CreateUser` call; this branch.
- **Status:** fixed for the management account; the member-account guardrail is tracked by F-0016.

## 2026-11-08: The orchestrator's fence survived dropping its token check

- **Rule:** a passing suite counts only if its tests could fail, and a surviving mutant on a
  critical path is a finding (`00_UniversalStandards/14_Test_Quality.md` §3); leases decide who may
  act, so the fence is a critical path.
- **Problem:** a hand mutant that fences board writes and pushes on the lease owner alone, without
  the token, passed all 30 tests on factory-orchestrator #2 (`e0ff447`). The fence's correctness
  then rests on owner IDs never repeating across runs, an invariant no test states.
- **Detection:** a hand-made mutant during the build session; a person, because no mutation gate
  runs in CI yet.
- **Root cause:** the stale-run tests (acceptance tests 6 and 7) change the token and the owner
  together, so no case holds the owner fixed and varies only the token; and the central factory
  has no mutation gate (StrykerJS is listed as To build in `17_Quality_Policy_Engine.md`).
- **Correction (planned):** a contract test where a lease held with token T2 and owner O refuses a
  write carrying the stale token T1 and the same owner O (KAN-14 item 9). Killing the mutant
  removes the need for an equivalence ruling.
- **Preventive action (planned):** a StrykerJS gate in the central factory (KAN-58), so a surviving
  mutant on a changed module is reported by a control, not found by a person.
- **Verification:** pending: the new test must fail against the owner-only mutant and pass against
  the real fence; KAN-58's fixture must fail on a surviving mutant.
- **Evidence:** factory-orchestrator #2 at `e0ff447`; KAN-14; KAN-58.
- **Status:** open.

## 2026-11-08: The board ticket's format had no contract

- **Rule:** contracts have one home, the playbook (`AGENTS.md` → Reuse Rules); work enters only as
  an approved spec (`AGENTS.md` → Agent Rules).
- **Problem:** the orchestrator's board port expects structured fields (title, task, acceptance
  criteria, scope, repository and base branch, approval), but nothing said how a Jira issue
  carries them. The Jira adapter, not yet built, would have invented the format, and a ticket
  written to a guessed format would be rejected or, worse, read wrongly.
- **Detection:** preparing the dry-run ticket (KAN-59); a person.
- **Root cause:** the MVP board path describes the trigger (the owner's move to Ready) but not the
  ticket's body (`06_AgentZone/03_Software_Factory_Intake.md`, `07_SoftwareFactory/01_Software_Factory.md`).
- **Correction:** the format is now written down: fixed `##` sections parsed strictly, with no
  custom fields, in `07_SoftwareFactory/01_Software_Factory.md` §3 (this change) and KAN-14.
- **Preventive action (planned):** the Jira adapter's contract tests: one rejection case per
  missing, empty, duplicated or malformed section, and KAN-59's real body as the valid case.
- **Verification:** pending until the adapter and its tests exist.
- **Evidence:** factory-orchestrator `src/ports.ts` (`BoardTicket`); KAN-14; KAN-59; this change.
- **Status:** open.

## 2026-11-09: The orchestrator's SLIs query metrics its code never emits

- **Rule:** telemetry ships with the first line of code, and evidence is telemetry (`AGENTS.md` →
  Observability Rules); the Build stage implements with telemetry from the first commit
  (`00_UniversalStandards/01_Deliverable_Lifecycle.md`).
- **Problem:** the orchestrator's design record defines its SLIs and SLO burn-rate alerts on
  metrics such as `orchestrator_dispatch_total`, but slice 1's code has no OpenTelemetry SDK and
  emits no metric, trace or log. Wired as it is, every alert would read an empty input.
- **Detection:** checking the build against the playbook before the real adapters; a person.
- **Root cause:** slice 1's acceptance tests cover the business rules only; nothing ties the metric
  names in a design record to what the code emits, so a record can promise signals the code never
  produces and every gate still passes.
- **Correction (planned):** telemetry before the real adapters: a shared `traced` wrapper, the RED
  metrics the design record names, and the Governor metrics (KAN-14 slice 2).
- **Preventive action (planned):** a test that a run of the acceptance suite emits every metric an
  SLI in the design record queries, so the record and the code cannot drift apart.
- **Verification:** pending: the test must fail on the code at `e0ff447` and pass once telemetry
  lands.
- **Evidence:** factory-orchestrator `design/service_design_record.v1.json`; `package.json` (no
  OpenTelemetry dependency) at `e0ff447`.
- **Status:** open.

## 2026-11-09: AWS infrastructure has no Terragrunt root or state backend to land in

- **Rule:** use Terragrunt to orchestrate Terraform, including bootstrap units (`AGENTS.md` → IaC
  Rules); AWS state lives in an S3 backend in a dedicated account
  (`03_InfrastructureZone/01b_AWS_Specifics.md`).
- **Problem:** Genesis's `bootstrap/aws` is bare Terraform (a VPC and the GitHub OIDC provider)
  with no remote state; its `environments/*/aws` files are empty; no `root.hcl` exists. The
  orchestrator's stores (lease and run tables, its role) and the messaging backbone (KAN-36) have
  nowhere to apply, so the dry run cannot reach real AWS.
- **Detection:** placing the orchestrator's stores unit; a person.
- **Root cause:** an ordering gap. Genesis's bootstrap slice is pending for the agent loop
  (`07_SoftwareFactory/01_Software_Factory.md` §3), and the agent loop's own AWS stores need that
  bootstrap first. No step in the plan runs first.
- **Correction:** none yet. The stores unit is drafted as a portable module and a staging unit that
  includes `root.hcl`; nothing is applied.
- **Preventive action (planned):** the owner decides whether the AWS bootstrap slice (state bucket,
  `root.hcl`, plan and apply identities) is built by hand as an MVP bench, later rebuilt by the
  agent loop as the workshop rules allow, and records the decision in this playbook.
- **Verification:** pending: a `terragrunt plan` of the bootstrap and of the stores unit in CI.
- **Evidence:** Genesis at `667eb1b` (`bootstrap/aws/main.tf`, empty `environments/staging/aws/`);
  KAN-14.
- **Status:** open.

## 2026-11-08: The branch-protection incident was never journaled

Rule: a merge to a protected branch needs a pull request and a human, enforced by branch protection with no bypass (AGENTS.md → Security Rules; INC-001).
Problem: the three repositories that hold the factory's main branches had no protection, so a direct push or an unreviewed merge was possible. INC-001 was recorded on 2026-10-26 and stayed open for thirteen days with no journal entry and no register row, so the production-readiness check did not see it.
Detection: a person, reviewing the build kickoff against the register.
Root cause: the incident record and the journal are written separately, and nothing requires one to name the other. The register check counts journal entries, not incident records.
Correction: an active ruleset "Protect Main Branch" with no bypass actors on the playbook (26828664), Genesis (26828926) and factory-orchestrator (26829160): a pull request is required, deletion and force pushes are blocked, and the gate checks are required.
Preventive action (planned, not implemented): an incident record names its journal entry, and the register check refuses an incident record that no entry names.
Verification: the three rulesets read back active, with an empty bypass list, on 2026-11-08. A direct push refused by the ruleset has not yet been shown, so this is fixed, not proven.
Evidence: docs/incidents/2026-10-26-INC-001-no-branch-protection.md; rulesets 26828664, 26828926, 26829160; factory-orchestrator PR #1.
Status: fixed.
Residual: approvals are 0 until agents act under their own identities; the designed-to-fail direct push is not yet run.

## 2026-11-08: A required check could be met by any app

Rule: a gate counts only as the required check from the central factory, and an agent cannot change its evaluator (AGENTS.md → Security Rules).
Problem: the six required checks on Genesis were created with source "Any source". A status with the same name, posted by any app installed on the repository, would have satisfied the check.
Detection: a person, reviewing the ruleset page before saving it.
Root cause: the ruleset page offered no GitHub Actions source for these checks, so the default was kept, and nothing checks the source of a required check.
Correction: all six checks set to integration_id 15368 (GitHub Actions) through the API. The read-back on 2026-11-08 shows 15368 on every one of them.
Preventive action (planned, not implemented): a check that reads each protected branch's ruleset and refuses any required check without integration_id 15368.
Verification: the ruleset read-back on 2026-11-08 (Genesis, 26828926). A designed-to-fail case has not been run, so this is fixed, not proven.
Evidence: rulesets 26828926, 26828664, 26829160.
Status: fixed.
Residual: a later edit in the ruleset page can reset the source, and Genesis's page cannot select GitHub Actions.

## 2026-11-08: The design record had no gate

Rule: every service has a design record, valid against service_design_record.v1 and passing design_record_rules.v1 (AGENTS.md → Application Architecture Rules).
Problem: the central gates do not validate a repository's design record. The orchestrator's record was checked by hand: valid against the schema, 0 of 20 rules failing, and DR-012 failing on a designed-to-fail case. A record that breaks a rule would merge.
Detection: a person, while adding the record.
Root cause: the rules and the reference checker (tests/contracts/design_record_reference.py) exist in the playbook, but the central gate has no step that calls them.
Correction: the orchestrator's record was validated locally; nothing validates it on CI yet.
Preventive action (planned): KAN-55, a central gate step that applies the rules at the playbook's pinned commit and fails closed.
Verification: pending.
Evidence: factory-orchestrator PR #1 (design/service_design_record.v1.json); tests/contracts/design_record_reference.py.
Status: open.

## 2026-11-08: The Genesis gate pin recorded as fixed on 2026-10-29 is @main on main

Rule: every repository calls the central gate by full commit SHA, never a tag or a branch (AGENTS.md → CI Rules).
Problem: Genesis's gate caller on main (commit 667eb1b) names sovereign-vpc-gcp's gates.yml at @main. Any change merged to that repository's main changes Genesis's evaluator without a review in Genesis. The 2026-10-29 entry records this pin as corrected to a full SHA (Genesis #3).
Detection: a person, reading the caller while building the orchestrator's CI.
Root cause: not established from a shallow clone. The 2026-10-29 correction had no check behind it: its preventive action was repository visibility, and no check reads caller pins, so a regression raised no signal. Genesis's own instructions (added in its PR #2) say "not even @main", so the rule is written but not enforced.
Correction: none yet.
Preventive action (planned): KAN-54, a pin check in the central gates, or a playbook contract test, that fails a caller pinned to a branch or tag, shown failing on a fixture; then Genesis's caller is repinned by a reviewed pull request.
Verification: pending.
Evidence: Genesis main 667eb1b; Genesis PR #2 (.github/copilot-instructions.md); the 2026-10-29 entry above; KAN-54.
Status: open.

## 2026-11-08: builder.spec.v1 and the price table have no contract

Rule: contracts have one home, and every agent input and output is a versioned schema validated at runtime (AGENTS.md → Reuse Rules and Agent Rules).
Problem: the Builder's input, builder.spec.v1, is named in the factory's docs but has no schema in the playbook's schemas/. The price table that turns token records into spend has none either. The orchestrator's dispatch and budget tests cannot be written against a contract.
Detection: a person, while drafting KAN-14 slice 1's acceptance tests.
Root cause: the boundary was described in the docs before its contract was written, and no check lists contracts that are named but undefined.
Correction: none yet.
Preventive action (planned): a playbook pull request that adds both schemas, an example of each, and contract tests, each with a case that must fail.
Verification: pending.
Evidence: 07_SoftwareFactory/01_Software_Factory.md; 06_AgentZone/03_Software_Factory_Intake.md; KAN-14.
Status: open.

## 2026-11-10: The journal's CAPA fields are not checked

- **Rule:** every finding is journaled in CAPA form: rule, problem, detection, root cause,
  correction, preventive action, verification, evidence, and status (`AGENTS.md` → Observability
  Rules; this journal's Format: CAPA).
- **Problem:** 8 of 29 entries do not carry the fields in the documented form. The five entries of
  2026-11-08 use plain `Rule:` lines instead of the bold list fields, and three entries (2026-10-28
  telemetry copies, 2026-10-29 checks proven to fail, 2026-10-29 cloud project outside the
  organization) have no Evidence field. A reader can follow them; the CAPA graph's extract step,
  which parses the fields strictly and rejects an entry it cannot read
  (`06_AgentZone/10_CAPA_Graph_and_Risk_Weighted_Learning.md` §4), would reject all eight.
- **Detection:** a person, while backfilling the register's references for `findings_register.v2`.
- **Root cause:** the format is written in this preamble, but the journal's checks test only that
  entries are appended and that each has a register row. Nothing reads an entry's fields. This
  recurs the 2026-10-29 finding that the append-only rule was not enforced: the same kind of
  journal rule with no check behind it; that preventive action covered only appending.
- **Correction:** none yet. Entries are never rewritten, so the eight stay as they are.
- **Preventive action (planned):** a field check in `tests/journal/` that fails a new entry missing
  any CAPA field in the bold list form, shown failing on a fixture first, with the existing eight
  entries listed as known exceptions rather than edited.
- **Verification:** pending.
- **Evidence:** the field count run against this journal on 2026-11-10; the register's
  `findings_register.v2` references for this entry (`recurs` F-0014).
- **Status:** open.

## 2026-11-11: Hosted gate runners float on ubuntu-latest

- **Rule:** pin completely, and everything runs in a pinned container (`AGENTS.md` → Container
  Rules); the factory installs its own pinned toolchain (`AGENTS.md` → CI Rules).
- **Problem:** the central gates and their callers default to `ubuntu-latest`. When that label moved
  to Ubuntu 26.04, the pinned `bubblewrap` version the gates install was no longer available, and
  aws-builder-agent's TypeScript sandbox tests failed (aws-builder-agent #21 and #22). The gates'
  result changed with no change to the gates or the caller.
- **Detection:** a person, reading the red checks' logs during the 2026-11-11 factory CI survey.
- **Root cause:** the runner OS is an input to every gate result but was left floating. The rule to
  pin completely is applied to images, packages and actions, and nothing checks the runner label.
- **Correction (interim containment):** sovereign-vpc-gcp pins the gates' default `runs-on` and
  every hosted fallback in `gates.yml`, `gates-selftest.yml`, `plan.yml` and `apply.yml` to
  `ubuntu-24.04`; aws-builder-agent then repins the gates to that merge commit.
- **Preventive action (planned):** KAN-66, the gates run inside a container image pinned by digest,
  so the hosted runner's OS no longer reaches the result.
- **Verification:** pending: the pin merged on sovereign-vpc-gcp `main`, then aws-builder-agent's
  gates green on its `main` after the repin.
- **Evidence:** aws-builder-agent #21 and #22 gate logs; sovereign-vpc-gcp branch
  `fix/pin-hosted-runner-ubuntu-24.04`; KAN-66.
- **Status:** open.

## 2026-11-11: The self-hosted runner pool sat at zero with nothing to scale it up

- **Rule:** compute runs only when called: runners are at zero when no work is queued (`AGENTS.md`
  → IaC Rules); queued-job age needs its own alert, and runner failures are metrics with alerts
  (`AGENTS.md` → CI Rules and Observability Rules).
- **Problem:** the managed groups `ci-runner-plan` and `ci-runner-apply` in `sovereign-vpc-488522`
  were resized to zero by hand to stop idle cost. Nothing scales them up when a job is queued, so
  sovereign-vpc-gcp #41 and #42 queued with no runner and no signal. The Terraform still declares
  `size = 1`, so the code and the live state disagree.
- **Detection:** a person, asking why #41 and #42 never started.
- **Root cause:** scale-to-zero was applied by hand without the scale-from-zero half: there is no
  trigger on a queued job, and no queued-job-age alert that would have shown the stall.
- **Correction (interim containment):** the owner resized `ci-runner-plan` to 1 at about 15:47 UTC
  so #41 and #42 could run, to be resized back to 0 when they finish.
- **Preventive action (planned):** KAN-67, a signature-verified `workflow_job` webhook received by
  Cloud Run at zero minimum instances creates one ephemeral VM per queued job, which deletes itself
  after its job; a sweep removes stale VMs, the Terraform declares no always-on capacity, and
  queued-job age gets an alert.
- **Verification:** pending: a job queued against an empty pool runs, and the pool returns to zero.
- **Evidence:** sovereign-vpc-gcp #41 and #42 runs; the managed-group resize on 2026-11-11; KAN-67.
- **Status:** open.

## 2026-11-11: Playbook pin bumps cannot pass the vendored-contracts check

- **Rule:** contracts have one home and are vendored as `.playbook/`, checked byte-for-byte against
  the pin (`AGENTS.md` → Reuse Rules); pins are updated through gated pull requests (`AGENTS.md` →
  Supply Chain Rules).
- **Problem:** in the consumer repositories, Dependabot bumps the playbook action's pin in
  `sync-playbook-rules.yml` without changing `.playbook/`. The consumer's "Vendored contracts match
  the pin" check fails on that pull request, because the vendored files are only regenerated after
  the bump merges, when the sync workflow runs on the push to `main`. Every playbook bump must
  therefore merge red, and `main` is out of sync until a second pull request merges.
  compliance-authority #10 fails this way, missing every contract added since `37853f5`.
- **Detection:** a person, reading the failing check's log on compliance-authority #10 during the
  2026-11-11 factory CI survey.
- **Root cause:** the sync was designed as a post-merge reaction to the pin, while the check that
  enforces it runs before the merge. Nothing produces the pin and the vendored files in the same
  change.
- **Correction:** none yet. compliance-authority #10 stays open until the corrected sync can
  replace it.
- **Preventive action (planned):** in agent-notepad, aws-builder-agent, compliance-authority and
  coqui-tts, Dependabot ignores the playbook action, and the sync workflow takes a `ref` input on
  `workflow_dispatch` so one pull request changes the pin and `.playbook/` together; the push
  trigger stays as a backstop.
- **Verification:** pending: a dispatched sync opens a pull request that passes the vendored-contracts
  check before it merges, in each of the four repositories.
- **Evidence:** compliance-authority #10, run 42997795613; each repository's
  `.github/workflows/sync-playbook-rules.yml` and `.github/dependabot.yml`.
- **Status:** open.

## 2026-11-11: aws-builder-agent declares its npm dependencies as caret ranges

- **Rule:** pin every input: packages by exact version in a committed lockfile, updated through
  gated pull requests, never through floating ranges (`AGENTS.md` → Supply Chain Rules).
- **Problem:** every dependency in aws-builder-agent's `package.json` is a `^` range (for example
  `"@opentelemetry/api": "^1.9.1"`). The lockfile fixes what is installed today, but any
  regeneration of it can move every package within its range without a reviewed change to the
  declared versions.
- **Detection:** a person, reading the manifest while preparing the repository's grouped
  Dependabot configuration on 2026-11-11.
- **Root cause:** not established. The other TypeScript repository, agent-notepad, declares exact
  versions; nothing in the central gates checks the manifest for ranges.
- **Correction:** none. The owner decided on 2026-11-11 to keep the ranges for now rather than
  convert them in the Dependabot change.
- **Preventive action (planned):** convert the manifest to exact versions in its own pull request,
  and a central gate check that fails a manifest declaring a range, shown failing on a fixture.
- **Verification:** pending.
- **Evidence:** aws-builder-agent `package.json` at `48edcd8`.
- **Status:** open.

## 2026-11-11: The playbook sync PR names the wrong source

- **Rule:** know what goes into every artifact and prove where it came from (`AGENTS.md` → Supply
  Chain Rules); contracts are vendored from the pinned playbook (`AGENTS.md` → Reuse Rules).
- **Problem:** the sync pull request's title, commit message and body name
  `peter-evans/create-pull-request@22a9089…` as the source of the vendored rules, not the
  playbook. A reviewer cannot tell from the pull request which playbook version it adopts.
  aws-builder-agent #9 shows it; the vendored `.playbook/README.md` in the same pull request
  names the playbook correctly (`590f09f`, the consumer's pin).
- **Detection:** a person, reading aws-builder-agent #9 on 2026-11-11.
- **Root cause:** `action.yml` reads `github.action_ref` and `github.action_repository` in the
  `with:` inputs of its nested `peter-evans/create-pull-request` step. There they name the nested
  action, not the playbook. Only the action's own `run` step reads them correctly. No test covered
  the action.
- **Correction:** none yet. aws-builder-agent #9 is held unmerged.
- **Preventive action (planned):** the vendor step publishes the playbook's ref and repository as
  outputs, the pull-request step reads those, and a contract test fails any nested-action step that
  reads `github.action_*`, shown failing on the action as it was. The contract tests run on changes
  to `action.yml`.
- **Verification:** pending: the test fails on the old action and passes on the fixed one, and the
  next sync pull request in a consumer names the playbook commit.
- **Evidence:** aws-builder-agent #9 (title and body, `.playbook/README.md`); `action.yml` at
  `af9d918`.
- **Status:** open.

## 2026-11-11: Six repositories have no protection on main

- **Rule:** staging and prod merges need human approval, enforced by branch protection with no
  bypass; agents cannot change their evaluator, and `main` requires the person's code-owner review
  (`AGENTS.md` → Security Rules and Agent Rules).
- **Problem:** sovereign-vpc-gcp, aws-builder-agent, agent-notepad, compliance-authority, coqui-tts
  and gcp-reviewer-agent have no ruleset and no branch protection on `main`. Anyone with write
  access can push directly, including to the central gates in sovereign-vpc-gcp, which every
  repository runs; the CODEOWNERS files merged on 2026-11-11 are not enforced there. The Playbook,
  Genesis and factory-orchestrator do have rulesets.
- **Detection:** a person, checking each repository's rules on `main` (`GET
  /repos/{repo}/rules/branches/main`) while triaging red runs on 2026-11-11.
- **Root cause:** rulesets were added repository by repository as each was set up; nothing lists
  which repositories lack one, and the playbook names no check for it.
- **Correction:** none yet. The owner applies the factory-orchestrator ruleset (no deletion, no
  force-push, pull request with code-owner review, required status checks) to the six repositories,
  sovereign-vpc-gcp first.
- **Preventive action (planned):** a scheduled check that fails when any factory repository's `main`
  lacks those rules, shown failing on one that does.
- **Verification:** pending: each of the six returns the four rule types on `main`.
- **Evidence:** `GET /repos/Drecoder/{repo}/rules/branches/main` for each repository on 2026-11-11;
  F-0025.
- **Status:** open.

## 2026-11-11: The sovereign-vpc-gcp apply has failed on every push since October

- **Rule:** read every red check's log; failed applies are metrics with alerts (`AGENTS.md` → CI
  Rules and Observability Rules).
- **Problem:** every apply on `main` has failed since October (#11 through #38), so "Apply (dev)"
  never ran: #38 merged but never reached GCP, and #39's plan fails on the missing output
  `inference_bench_sa_email`. Live state and `main` diverged for weeks (issue #26).
- **Detection:** a person, surveying the factory's red checks on 2026-11-11; no alert fired.
- **Root cause:** two defects in the apply's gates call: it omits `no-image-reason`, so the image
  rule fails closed, and the Debian 12 self-hosted runner has no Python 3.12 for `setup-python`,
  which also causes the exit-127, missing-coverage and license-scan errors. Nothing alerts on a
  failed apply.
- **Correction:** sovereign-vpc-gcp #44 adds `no-image-reason` to `apply.yml`; a runner image on an
  exact Ubuntu 24.04 image (Python 3.12 available) replaces `debian-cloud/debian-12`. Then an apply
  lands #38, and #39 can plan.
- **Preventive action (planned):** a failed-apply metric with an alert (the observability rule
  above), tracked with KAN-67's runner work.
- **Verification:** pending: an apply on `main` succeeds and #39's plan passes.
- **Evidence:** sovereign-vpc-gcp run 41755822228 (log lines 3143 and 12818); run 41755407595 (#39);
  issue #26; #44.
- **Status:** open.

## 2026-11-11: Genesis applies on every push to main

- **Rule:** plan, never apply outside the separate post-merge pipeline with its own scoped identity;
  Terragrunt, never bare `terraform`; Genesis merges need human approval (`AGENTS.md` → Agent, IaC
  and Governance Rules).
- **Problem:** `.github/workflows/terraform-apply.yml` runs `terraform apply -auto-approve` on every
  push to `main`, with bare `terraform` and a hard-coded mock token. Today it targets a placeholder
  endpoint and fails, but any merge triggers it, and Genesis is the repository that owns the
  guardrails.
- **Detection:** a person, reading Genesis's workflows while triaging its four red pull requests on
  2026-11-11.
- **Root cause:** the workflow predates the playbook's apply rules and was never brought under them;
  no check lists workflows that apply on push.
- **Correction:** planned as Genesis PR 1: the apply runs on `workflow_dispatch` only, merged before
  any other Genesis change.
- **Preventive action (planned):** the Terragrunt and pinned OpenTofu layout decided for Genesis,
  with apply in its own pipeline and identity.
- **Verification:** pending: a push to Genesis `main` starts no apply.
- **Evidence:** Genesis `.github/workflows/terraform-apply.yml` at `main`; Terraform Apply runs on
  `main`, latest failure at `667eb1b`.
- **Status:** open.

## 2026-11-11: A Genesis governance module file holds only a file path

- **Rule:** `terragrunt hcl fmt` and `validate` pass before IaC work is done (`AGENTS.md` → IaC
  Rules and Local Validation Commands).
- **Problem:** `modules/governance/gcp/org_policy_identity_controls.tf` contains only the Windows
  path `C:\WS\genesis\modules\governance\gcp\org_policy_identity_controls.tf`. The HCL gate stops on
  it with "Invalid character", and the identity org-policy controls it should hold are missing.
- **Detection:** a person, reading the HCL gate's log on Genesis #3 on 2026-11-11.
- **Root cause:** not established; the path looks pasted or redirected into the file in place of its
  contents.
- **Correction:** none yet. The owner restores the file from the local copy, or removes it if it was
  never meant to be committed.
- **Preventive action (planned):** the HCL gate already fails closed on it; no new control.
- **Verification:** pending: the HCL gate passes on Genesis.
- **Evidence:** Genesis #3, HCL gates log.
- **Status:** open.

## 2026-11-11: Genesis CI cannot pass: no OpenTofu, no quality file, no image declaration

- **Rule:** the factory installs its own pinned toolchain; each repository holds
  `.ci/quality.v1.json`; every service ships an image or declares why not (`AGENTS.md` → CI, Test
  Quality and Container Rules).
- **Problem:** no Genesis pull request can pass: Terratest fails with `exec: "tofu": executable file
  not found in $PATH`, the quality gate fails closed on the missing `.ci/quality.v1.json`, and the
  image rule fails because the caller sets neither `image-target` nor `no-image-reason`. Genesis #1,
  #3, #4 and #5 are all red for these reasons, besides F-0041 and F-0043.
- **Detection:** a person, reading each red check's log on Genesis #1, #3, #4 and #5 on 2026-11-11.
- **Root cause:** the central gates gained these requirements after Genesis's caller was written,
  and Genesis moved to OpenTofu without the gates installing it.
- **Correction:** planned: Genesis's caller adds `no-image-reason` and is repinned from `@main` to a
  commit SHA (KAN-54); the central gates install pinned, checksum-verified OpenTofu; Genesis adds
  `.ci/quality.v1.json`.
- **Preventive action (planned):** consumer repins remain the test of each consumer (`AGENTS.md` →
  CI Rules); the repin carries the new requirements in the same pull request, as aws-builder-agent
  #23 does.
- **Verification:** pending: Genesis #4's gates pass.
- **Evidence:** Genesis #1, #3, #4 and #5 check logs, 2026-11-11.
- **Status:** open.

## 2026-11-11: Genesis's test dependencies carry two critical CVEs

- **Rule:** every vulnerability scanner goes through one severity gate, and pins are updated through
  gated pull requests (`AGENTS.md` → CI and Supply Chain Rules).
- **Problem:** Trivy blocks every Genesis pull request on `github.com/hashicorp/go-getter` 1.7.1
  (CVE-2024-3817) and `google.golang.org/grpc` 1.56.3 (CVE-2026-33186), both CRITICAL. Both are
  indirect, pulled in only by Terratest 0.46.3, so they are in test code and never in what Genesis
  deploys.
- **Detection:** the Trivy gate, on Genesis pull requests; traced to Terratest by a person on
  2026-11-11.
- **Root cause:** Genesis had no Dependabot configuration, so the indirect modules were never bumped
  (Genesis #5 adds one).
- **Correction:** planned: bump Terratest so both modules update, or the owner turns on Dependabot
  security updates for Genesis; Genesis #5 stays unmerged until Genesis CI is green.
- **Preventive action (planned):** Genesis #5's Dependabot configuration (go_modules with a
  Terratest, `golang.org/x` and grpc group).
- **Verification:** pending: Trivy passes on Genesis.
- **Evidence:** Genesis #4 and #5 Trivy logs; Genesis #5.
- **Status:** open.

## 2026-11-11: The aws-builder-agent runtime image carries six critical CVEs

- **Rule:** an image finding is fixed at its source, never excepted; base images pinned by digest,
  downloads by checksum, packages by exact version (`AGENTS.md` → Container and Supply Chain Rules).
- **Problem:** the first scan of the Builder's runtime image blocks on six CRITICAL findings: Go
  `stdlib` 1.22.7 and `grpc` 1.59.0 in the `terraform` 1.9.8 binary; `stdlib` 1.23.1, `grpc` 1.66.0
  and `labstack/echo` 4.11.4 in the `terragrunt` 0.67.16 binary; and `zlib1g` 1.2.13
  (CVE-2023-45853) in the `node:22-bookworm-slim` base. The same Dockerfile pins the base by tag,
  downloads both tools without checksums, installs apt packages unversioned, and installs
  `terraform` though the factory chose OpenTofu.
- **Detection:** the image gate, on aws-builder-agent #23, the first pull request to set
  `image-target`.
- **Root cause:** the image was never scanned: the repository's gate pin predated the image rule, so
  its toolchain versions aged without a signal.
- **Correction:** pending the owner's choice, inside #23: OpenTofu and a current terragrunt (option
  A) or current terraform and terragrunt (option B), each checksum-verified, with the base pinned by
  digest.
- **Preventive action (planned):** the image gate now runs on every pull request; Dependabot's
  docker ecosystem watches the base digest.
- **Verification:** pending: the image gate passes on #23 and on `main` after merge.
- **Evidence:** aws-builder-agent #23, job 130694386871.
- **Status:** open.

## 2026-11-11: Image builds download external files with no retry

- **Rule:** every remote call has a timeout and retries with backoff where idempotent (`AGENTS.md` →
  Application Architecture Rules); read every red check's log (`AGENTS.md` → CI Rules).
- **Problem:** two image builds fail on one transient network error: the Playbook's anti-pattern
  toolchain image got a 504 downloading Trivy 0.71.1 from GitHub releases (red on `main` since
  2026-11-09, because the workflow reruns only when its paths change), and coqui-tts #3 hit a
  connection reset downloading the ffmpeg source tarball (#4, #7 and #8 fail at the same step,
  unconfirmed).
- **Detection:** a person, reading the red runs on 2026-11-11.
- **Root cause:** the downloads use `curl -sSf` with no `--retry`, and nothing reruns a workflow
  that failed on an infrastructure error.
- **Correction:** rerun the anti-pattern catalog workflow; add `--retry 5 --retry-all-errors` with a
  connect timeout to both downloads, keeping the checksum verification.
- **Preventive action (planned):** the same retry on every external download in a Dockerfile; rig
  classifies such failures as `infra`, which go to a person (`AGENTS.md` → Agent Rules).
- **Verification:** pending: the anti-pattern catalog is green on `main`, and coqui-tts's image
  builds.
- **Evidence:** Playbook run 42569537837 (`curl: (22) ... 504`); coqui-tts #3 build log;
  `tests/antipatterns/toolchain/Dockerfile`.
- **Status:** open.

## 2026-11-11: Agent pull requests are authored as the owner

- **Rule:** agents author changes under their own App identities, never the person's, and `main`
  requires the person's code-owner review (`AGENTS.md` → Agent Rules and Security Rules).
- **Problem:** every pull request the coding agent opened on 2026-11-11 (for example
  sovereign-vpc-gcp #43 and #44, aws-builder-agent #23 and #24, Playbook #72 to #75) is authored
  by the owner's account, because the agent acts through the owner's GitHub connection. GitHub
  never requests a review from a pull request's author, so none reaches the owner's "Needs your
  review", and the owner cannot approve them; a ruleset that required code-owner review would
  block every merge. Bot-authored pull requests (Dependabot, github-actions) are routed and
  approvable correctly.
- **Detection:** a person, comparing the inbox's "Needs your review" and "Waiting for review or
  checks" sections on 2026-11-11.
- **Root cause:** the per-agent GitHub App identity the rule requires does not exist yet, and the
  agent's session has only the owner's credentials.
- **Correction (interim containment):** the agent opens pull requests only on the owner's explicit
  go-ahead, never merges, and states in each pull request that it is agent-authored; sovereign-vpc-gcp's
  ruleset requires checks with 0 approvals until this is fixed.
- **Preventive action (planned):** KAN-69, a GitHub App per agent with no `workflows` permission,
  its key non-exportable in Cloud KMS; then every factory ruleset requires code-owner review.
- **Verification:** pending: an agent pull request authored by the App appears in the owner's
  "Needs your review" and merges only after the owner's approval.
- **Evidence:** the authors of the pull requests above; sovereign-vpc-gcp ruleset 27052237;
  KAN-69.
- **Status:** open.

## 2026-11-11: dependency_patch promoted to L3 below its interim evidence target

- **Rule:** autonomy is granted per process class through a reviewed change, one level at a time,
  and L3 needs at least 300 defect-free events at 95% confidence (`AGENTS.md` → Autonomy Rules;
  `schemas/autonomy_policy.v1.json` interim targets).
- **Problem:** the owner promoted `dependency_patch` from L1 to L3 on the evidence of a run of
  Dependabot pull requests approved without a change, about a dozen, not 300, and skipping L2.
  The promotion is real, so the policy now differs from the evidence its own target requires.
- **Detection:** the agent, checking the interim targets while drafting the promotion.
- **Root cause:** human review of these pull requests was the factory's bottleneck. The owner was
  approving single-package updates the deterministic gates already fully cover, and the review
  added no detection (`10_Autonomy_by_Evidence.md`: the human adds no detection).
- **Correction:** the promotion is narrowed instead of withheld. Only Dependabot pull requests that
  change only manifests and lockfiles, with patch or minor updates, merge without a person, and
  only after every required check on `main` is green, including CRAP and mutation
  (sovereign-vpc-gcp `dependabot-auto-merge.yml`, 9 cases, 5 of 5 condition mutants killed). A
  repository without required checks never auto-merges.
- **Preventive action (planned):** count each auto-merged update as an event and each defect
  traced to one (a revert, an incident) as a defect. Demotion is automatic on a defect or an
  out-of-control signal, as for any class.
- **Verification:** pending: 300 defect-free auto-merged events at 95% confidence, which closes this
  entry; any traced defect demotes the class.
- **Evidence:** sovereign-vpc-gcp #47; this pull request's policy change.
- **Status:** open.

## 2026-11-11: A skipped required check counted as passed

- **Rule:** a skipped job is not a pass (`AGENTS.md` → CI Rules: "the factory tests itself").
- **Problem:** GitHub treats a skipped required check as passed. When "Detect stacks" failed on
  Genesis #6, every stack job was skipped, so the pull request showed as mergeable with HCL and
  Semgrep never having run; only secret scanning had passed.
- **Detection:** the owner, reading the check list before a merge and refusing to merge a build
  whose gates had skipped.
- **Root cause:** the rulesets required individual gate jobs by name, and GitHub's merge rules
  cannot tell a legitimate skip (a stack the repository does not have) from a gate that did not
  run because an earlier job failed.
- **Correction:** a Gates verdict job in the shared gates (sovereign-vpc-gcp #48). It always runs,
  works out from the detected stacks and the inputs which jobs had to run, and fails unless every
  one of them succeeded; a failed Detect stacks fails it outright.
- **Preventive action:** each repository requires the one check, `gates / Gates verdict`, in place
  of a list of job names, once it repins.
- **Verification:** self-test `verdict`, 11 cases: every skipped or failed gate that applies fails
  the verdict, including the failed-Detect case, and legitimate skips pass; all 6 mutants of its
  logic killed. Live: `plan / gates / Gates verdict` passed on #48's own plan run.
- **Evidence:** sovereign-vpc-gcp #48 (merge 74be340); Genesis #6's check list.
- **Status:** proven. Residual: the rulesets still name the old checks until each repository
  repins.

## 2026-11-11: Genesis's ruleset required checks that never report

- **Rule:** required checks must match check-run names exactly, or nothing can merge
  (`AGENTS.md` → CI Rules; F-0038).
- **Problem:** the ruleset applied to Genesis's `main` required status contexts that no Genesis
  workflow reports, so every pull request would wait forever for them.
- **Detection:** the owner, reading back the ruleset after applying it.
- **Root cause:** the required contexts were written from the job names in the shared workflow,
  not read from the check runs Genesis's caller actually produces (`gates / gates / …`).
- **Correction:** the owner reapplied the ruleset with the three contexts Genesis reports.
- **Preventive action:** rulesets require the single `gates / Gates verdict` context after each
  repin (F-0048), so there is one name to get right instead of a list.
- **Verification:** the owner's read-back shows the three reporting contexts.
- **Evidence:** the owner's `gh api` ruleset read-backs, 2026-11-11.
- **Status:** fixed.

## 2026-11-11: Mutation testing crashed on every TypeScript repository

- **Rule:** mutation score is tracked with a floor in CI, and each check is shown to fail on the
  defect it guards against before it counts (`AGENTS.md` → Test Quality Rules, CI Rules).
- **Problem:** Stryker rewrites `tsconfig.json` and loads `typescript` from its own install folder,
  which the gate keeps apart from the repository. Every consumer has a `tsconfig.json`, so the
  mutation gate crashed on all of them with "Cannot find package 'typescript'". It failed closed:
  it would have blocked every TypeScript repository, never let one through.
- **Detection:** the agent, running the gate's exact Stryker configuration on factory-orchestrator
  and aws-builder-agent to measure their mutation floors before they repinned.
- **Root cause:** the self-test fixture had no `tsconfig.json`, so it never exercised the path every
  real consumer takes.
- **Correction:** the gate installs the repository's exact `typescript` version, read from its
  `node_modules` after `npm ci`, beside Stryker (sovereign-vpc-gcp #49).
- **Preventive action:** a self-test case with a `tsconfig.json` and a pinned `typescript`.
- **Verification:** the case was committed first and failed with the exact error the real
  repositories hit; after the fix, 12 of 12 mutation cases pass.
- **Evidence:** sovereign-vpc-gcp #49 (merge 6d595f1).
- **Status:** proven.

## 2026-11-11: An orchestrator takeover of a retried attempt is rejected to Blocked

- **Rule:** invalid payloads are rejected, never repaired, so the orchestrator must build a valid
  one (`AGENTS.md` → Agent Rules: schemas at every boundary).
- **Problem:** when a lease expires with no CI result, the orchestrator takes it over and
  re-dispatches the same attempt. For attempt 2 or 3, `builder.spec.v1` requires a
  `failure_delta`, but the takeover sent none, so the spec was rejected and the ticket went to
  Blocked instead of being re-dispatched.
- **Detection:** a control: a test written to kill a surviving mutant of the FI-01b bound
  ("answered attempts do not use up the takeover budget") failed with `rejected`.
- **Root cause:** the takeover path reused the first-pickup dispatch, which sends no failure delta;
  no test covered a takeover after a bounce.
- **Correction:** a takeover of attempt 2 or later re-sends the failure that started the attempt,
  read from the runs store. Fixed with FI-01b (silent takeovers bounded by unanswered dispatches)
  and FI-04b (a bounce raises the fencing token) on factory-orchestrator branch
  `fix/fi-01b-fi-04b-bounded-takeover`.
- **Preventive action:** acceptance tests for each takeover path, committed failing first.
- **Verification:** pending merge: 60 of 60 tests pass with every line of `orchestrator.ts`
  covered; all 9 mutants of the new controls are killed; the AFDF baseline's FI-01b and FI-04b
  injection cases now pass.
- **Evidence:** factory-orchestrator commits 664e94f (tests) and 5f3e0e7 (fix), not yet in a
  pull request.
- **Status:** open.

## 2026-11-11: CI jobs wait minutes for every runner to install its tools

- **Rule:** compute runs only when called and scales to zero (`AGENTS.md` → IaC Rules), and the
  owner's time is the factory's bottleneck.
- **Problem:** the private runner pool gives each job a fresh VM, which installs its packages,
  downloads the GitHub runner, and installs its dependencies before the job starts. Each pull
  request's plan workflow needs two such cycles on the one VM, so three queued pull requests waited
  about six cycles, most of it setup.
- **Detection:** the owner, waiting on a `Plan (dev)` check that sat queued with the VM running.
- **Root cause:** the runner image is stock Debian; everything a job needs is installed at boot,
  every boot.
- **Correction (planned):** bake the runner image once (packages and the checksum-verified runner)
  and boot it by name; the startup script skips the installs when the image carries the pinned
  runner version and installs as before on any other image. Built on sovereign-vpc-gcp branch
  `feat/baked-runner-image`, not yet pushed.
- **Preventive action:** the image name is the pin; a new bake changes nothing until a reviewed
  pull request points the pool at it.
- **Verification:** pending: a job's start time after a VM boots, before and after.
- **Evidence:** sovereign-vpc-gcp plan runs for #46, #47 and #48 (queued 2026-11-11).
- **Status:** open.

## 2026-11-16: Mutation testing crashed on every repository on typescript 7

- **Rule:** every repository tracks its mutation score with a floor (`AGENTS.md` → Test Quality
  Rules), and the factory fixes its own CI failures (`AGENTS.md` → CI Rules).
- **Problem:** typescript 7, the native compiler, ships no JavaScript compiler API. Stryker parses
  `tsconfig.json` through that API, and since F-0050 the gate installs the repository's own
  typescript beside Stryker, so on aws-builder-agent (typescript 7.0.2) mutation crashed with
  "ts.parseConfigFileTextToJson is not a function" before the first mutant. It failed closed, so
  nothing passed, but the Builder could not get a mutation floor.
- **Detection:** the agent, running the gate's exact Stryker configuration on aws-builder-agent to
  measure its floor before the MVP repin.
- **Root cause:** the F-0050 fix assumed every typescript release has the JavaScript API; the
  self-test covered typescript 6 only.
- **Correction:** for a repository on typescript 7 or later the gate puts a pinned typescript 6.0.3
  (`STRYKER_TYPESCRIPT_API`) beside Stryker for its tsconfig parse; the repository's own typescript
  still runs its tests (sovereign-vpc-gcp #50).
- **Preventive action:** a self-test case for a typescript 7 repository.
- **Verification:** pending merge: the case was committed first and failed with the exact error;
  after the fix 13 of 13 mutation cases pass, and aws-builder-agent measured 945 of 986 mutants
  killed (host run, provisional).
- **Evidence:** sovereign-vpc-gcp #50 (commits f32264e, 7195458).
- **Status:** open.

## 2026-11-16: Genesis has never implemented GOV-002 (no service-account keys)

- **Rule:** every `GOV-*` guardrail is implemented in Genesis from the vendored baseline, staged in
  dry run, then enforced (`AGENTS.md` → Governance Rules); GOV-002's baseline mode is `enforce`.
- **Problem:** `modules/governance/gcp/org_policy_identity_controls.tf`, the file meant for the
  identity controls, was empty from Genesis's first commit and since 2026-05-09 has held only a
  pasted Windows path. `constraints.tf` names `iam.disableServiceAccountKeyCreation` and
  `iam.disableServiceAccountKeyUpload`, but no policy applies them. Service-account key creation
  and upload, which the Security Rules forbid, are not denied by any org policy from Genesis.
- **Detection:** the agent, reading the red `HCL gates` log on Genesis #7 ("Invalid character" on
  line 1 of that file) and tracing the file's history.
- **Root cause:** the governance module was written by hand rather than generated from the
  baseline, and nothing compares the policies Genesis applies with the baseline's controls; until
  Genesis #7 no gate ran on Genesis's HCL at all.
- **Correction (planned):** Genesis #7 removes the corrupt line, so the file is valid and says what
  is missing (containment, not a fix). A separate governance pull request implements GOV-002 from
  the baseline in dry run, on the highest-scrutiny path with the owner's approval, then enforces it,
  and audits which other baseline controls Genesis lacks.
- **Preventive action:** generate Genesis's org policies from `governance_baseline.v1.json` and
  check in CI that every control with a GCP org-policy status is applied.
- **Verification:** pending: GOV-002 in dry run, then `adversarially_verified` (a denied key
  creation and a denied upload), then enforced.
- **Evidence:** Genesis #7, job 130898665766; Genesis commit b32f454.
- **Status:** open.

## 2026-11-16: The Go gate installed a hard-coded Go version

- **Rule:** the factory is self-contained and installs a pinned toolchain (`AGENTS.md` → CI Rules).
- **Problem:** both Go job shapes installed Go 1.23. Genesis's `go.mod` requires 1.26.3, so its
  Go gate stopped at "go.mod requires go >= 1.26.3 (running go 1.23.12; GOTOOLCHAIN=local)". The
  local toolchain setting correctly refused to download another Go; the gate never ran Genesis's
  vet, build, tests or vulnerability scan.
- **Detection:** the gate itself, failing closed on Genesis #7.
- **Root cause:** the Go version was written into the workflow instead of read from the repository
  it gates; the gate had no Go self-test.
- **Correction:** `GATE_GO_VERSION` resolves the highest version any built `go.mod` requires (its
  toolchain directive, else its go directive, `X.Y` meaning `X.Y.0`), and both job shapes install
  exactly that version (sovereign-vpc-gcp #52).
- **Preventive action:** `tests/gates/go/cases.sh` and a `go-version` self-test job.
- **Verification:** pending merge: the 10 cases were committed first and all failed on 6d595f1;
  with the fix 10 of 10 pass, and on Genesis the resolver gives 1.26.3.
- **Evidence:** sovereign-vpc-gcp #52 (commits 73adfef, 820fb07); Genesis #7, job 130898665696.
- **Status:** open.

## 2026-11-16: Genesis runs its own plan and apply workflows outside the central CI

- **Rule:** CI lives in one reusable workflow, with no per-repository CI; anything that touches a
  cloud runs from the central pool (`AGENTS.md` → CI Rules).
- **Problem:** Genesis keeps `terraform-plan.yml` and `terraform-apply.yml`. The plan workflow pins
  actions by tag, installs `terraform` instead of the pinned OpenTofu, runs Terratest a second time
  without OpenTofu (so its "Build and Plan" check fails on every pull request), and plans against a
  mock token, which proves nothing.
- **Detection:** the agent, reading the red "Build and Plan" log on Genesis #7.
- **Root cause:** the workflows predate the central CI and were never retired when the gates came
  in.
- **Correction (planned):** Genesis #7 retires both; Terratest already runs in the central Go gate
  with `install-opentofu`, and Genesis's plan and apply move to the central `iac.yml` (KAN-72,
  KAN-73). No apply runs from Genesis until then.
- **Preventive action:** a central check that a consumer's `.github/workflows` holds only its
  gates caller and the shared callers.
- **Verification:** pending: Genesis #7 green with no per-repository workflow.
- **Evidence:** Genesis #7, job 130898607600.
- **Status:** open.

## 2026-11-16: Two factory repositories have no Dependabot security updates

- **Rule:** every factory repository has vulnerability alerts and Dependabot security updates on
  (`AGENTS.md` → Security Rules).
- **Problem:** `setup-auto-merge-security.sh` turned them on for the repositories it lists; Genesis
  and gcp-reviewer-agent are not among them. Genesis carries two CRITICAL vulnerabilities in
  Terratest's indirect dependencies (`hashicorp/go-getter` 1.7.1, CVE-2024-3817;
  `google.golang.org/grpc` 1.56.3, CVE-2026-33186) and no pull request was ever opened to fix them.
- **Detection:** the Trivy gate blocked both on Genesis #7; the agent then compared the script's
  repository list, as the owner ran it, with the factory repositories.
- **Root cause:** the script's repository list was written by hand and missed two repositories.
- **Correction (planned):** add both repositories to the script and run it; bump both dependencies
  in Genesis #7 (go-getter 1.7.4 or later, grpc 1.79.3 or later).
- **Preventive action:** derive the script's list from the findings register's component registry.
- **Verification:** pending: both settings read back on, and Genesis #7's Trivy gate green.
- **Evidence:** Genesis #7, job 130898610397 (`trivy: 71 finding(s), 2 blocking`).
- **Status:** open.

## 2026-11-16: The CRAP gate blocked the agent's own regression

- **Rule:** ratchet the past: no existing function's CRAP, and no module's mutation score or
  complexity, gets worse than its baseline (`AGENTS.md` → Test Quality Rules).
- **Problem:** the agent's FI-01b fix put the takeover bound inside `#pickUp`, raising its
  complexity from 5 to 8 and the module's existing-function total from 101 to 104, and its new
  code left orchestrator.ts's mutation score at 84.2% against a base of 84.9%.
- **Detection:** the CRAP gate (Policy Engine 2.2.0) blocked factory-orchestrator #8 on QP-020,
  QP-021 and QP-022 on its first run. A check shown to work on a real change, not a fixture.
- **Root cause:** the fix added branches to an existing function instead of a new one, and its
  tests did not pin which previous result a takeover re-sends.
- **Correction:** the takeover and dispatch tail moved into a new `#start` (existing total 100,
  `#pickUp` 4), and four tests aimed at the surviving mutants raised orchestrator.ts to 87.2%.
- **Preventive action:** the agent measures complexity with the gate's own script and the base's
  mutation score before pushing a change to an existing module.
- **Verification:** pending: the re-run of #8's CRAP and Mutation gates.
- **Evidence:** factory-orchestrator #8 (commits 928697c, 5231e2e).
- **Status:** open.

## 2026-11-16: Dependabot bumps merged a manifest without its lockfile

- **Rule:** auto-merge is limited to a class promoted to L3 (`AGENTS.md` → Autonomy Rules); pin
  every input in a committed lockfile (`AGENTS.md` → Supply Chain Rules).
- **Problem:** coqui-tts merged three Dependabot bumps that changed `pyproject.toml` alone (#12
  OpenTelemetry, #14 torchaudio, #16 pytest). The image installs from the hashed lockfiles, so it
  kept the old versions while every gate stayed green, and `torchaudio==2.11.1` beside
  `torch==2.6.0+cpu` cannot be resolved. compliance-authority has the same drift (pydantic,
  pytest). Replayed against coqui-tts #13 (`torch==2.15.0`, dropping `+cpu`), the auto-merge
  eligibility check answered "Eligible: every condition holds": a control admitting what it must
  refuse. Nothing has auto-merged; the gap is open until sovereign-vpc-gcp #53 merges.
- **Detection:** the owner, reviewing coqui-tts #13; the agent replayed the eligibility check and
  compared every manifest pin with both lockfiles.
- **Root cause:** the eligibility rule accepted any change confined to manifests and lockfiles, not
  a manifest that moves with its lockfile; and no gate compared a manifest with the locks built from
  it, because the build reads only the locks.
- **Correction:** containment by the owner: #13 closed, auto-merge off on coqui-tts. coqui-tts #18
  reverts the three manifest-only bumps and stops version updates of torch and torchaudio (security
  updates still open). sovereign-vpc-gcp #53: eligibility refuses a manifest changed without the
  lockfile beside it, and `GATE_LOCK_MATCH` fails a manifest pin the locks do not have.
- **Preventive action:** both checks run in the central factory with self-tests committed failing
  first; the same class of gap is related to F-0047 (`dependency_patch` promoted below its evidence
  target).
- **Verification:** pending merge: auto-merge cases 16 of 16, lockfile cases 11 of 11; on real
  repositories coqui-tts `main` fails (9 pins), coqui-tts #18 passes, compliance-authority `main`
  fails (3 pins).
- **Evidence:** coqui-tts #12, #13, #14, #16, #18; sovereign-vpc-gcp #53 (commits f887418,
  69baf77).
- **Status:** open. This is the last hand-written entry: from here findings are opened by controls
  as issue-backed records and projected into this journal (KAN-60, owner decision 2026-11-16).

## 2026-11-16: The governance baseline stages guardrails that cannot run in dry run

- **Rule:** every new or changed guardrail is staged in dry run before it is enforced
  (`AGENTS.md` → Governance Rules).
- **Problem:** Google Org Policy accepts a dry-run policy only for custom constraints, managed
  constraints and four legacy ones (service usage, endpoint usage, TLS versions, TLS cipher
  suites). The baseline's GCP controls name legacy constraints (GOV-002
  `iam.disableServiceAccountKeyCreation` and `…Upload`; GOV-006, 007, 009, 011 and 012 likewise),
  so the baseline's own staging rule cannot be met for them.
- **Detection:** the agent, preparing KAN-76 slice 1 (GOV-002 in dry run), from Google's "Test
  organization policies" limitations.
- **Root cause:** the baseline was written against legacy constraint names without checking each
  constraint's dry-run support.
- **Correction (planned):** the baseline names the managed equivalents (for example
  `iam.managed.disableServiceAccountKeyCreation`), each checked against Google's per-constraint
  dry-run flag, and marks any control without one as a custom constraint or a documented
  exception; owner-reviewed.
- **Preventive action:** a contract test that refuses a baseline control whose constraint cannot be
  dry-run.
- **Verification:** pending: the baseline change and its contract test, then GOV-002 in dry run.
- **Evidence:** KAN-76 comments of 2026-11-16; Genesis #8.
- **Status:** open.

## 2026-11-16: The plan pool sat at zero again, and four PR gates queued over three hours with no alert

- **Rule:** queued-job age needs its own alert, and runner failures are metrics with alerts
  (`AGENTS.md` → CI Rules, Observability Rules); compute runs only when called (`AGENTS.md` → IaC
  Rules).
- **Problem:** `ci-runner-plan` was at target size 0 from after 2026-11-12 01:18:32 UTC (the last
  plan job, `ci-runner-plan-8hcr-2e5f5f`) until about 07:55 UTC on 2026-11-16. The required `gates /
  Gates (single job)` jobs of sovereign-vpc-gcp #50, #51, #52 and #53 queued with no runner; #50's
  waited 3 h 17 min 39 s (04:39:30 to 07:57:09 UTC). Nothing alerted.
- **Detection:** a person: the agent reading the queued checks at session start, then the owner
  reading the group's live size.
- **Root cause (DRAFT):** F-0034's containment, resizing by hand, is the only way the pool scales,
  and its preventive action (KAN-67 plus a queued-job-age alert) is not built. A pool at zero and a
  broken pool look the same from GitHub.
- **Correction:** the owner resized `ci-runner-plan` to 1 at about 07:55 UTC;
  `ci-runner-plan-rbs4-f87bed` picked up #50's job at 07:57:09.
- **Preventive action (DRAFT):** a queued-job-age metric with an alert for every `sovereign-*`
  label, built first, then the elastic plan pool (0 idle, burst to 3–4 Spot VMs on queue depth;
  design record before build; KAN-67). The alert is also a KAN-60 trigger ("a queued job past its
  age threshold").
- **Verification (DRAFT):** a job queued against an empty pool raises the alert within its threshold
  (designed-to-fail case), and the pool returns to zero after the job.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#84](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/84)
  (the finding); runs 43805413928, 43805524210, 43818233175, 43821351066; Plan (dev) for #49
  completed 2026-11-12T01:18:32Z; sovereign-vpc-gcp
  `docs/incidents/2026-11-16-INC-008-plan-pool-left-at-zero.md`.
- **Status:** open.

## 2026-11-16: The apply workflow has been disabled for twelve days with no signal

- **Rule:** failed applies are metrics with alerts; a failure found by a person looking is a finding
  in itself (`AGENTS.md` → Observability Rules).
- **Problem:** sovereign-vpc-gcp's `apply.yml` is `disabled_manually`, last changed
  2026-11-03T19:59:17-06:00, after its last run (41755822228, 2026-11-04, failed). #47, #48 and #49
  merged on 2026-11-12 and started no apply. INC-006's report job, which opens the "Apply failing on
  main" issue, lives in the same workflow, so disabling it also silenced its alarm. Hand resizes of
  the runner groups stay in place, because nothing reconciles the declared state.
- **Detection:** a person: the agent, listing the repository's workflows while looking for the
  runner outage.
- **Root cause (DRAFT):** the signal for a broken apply is emitted from inside the workflow it
  watches, so the containment for a failing apply (disabling it) also removes the signal.
- **Correction:** none yet. Re-enabling waits on the two apply blockers (sovereign-vpc-gcp #44 and
  the runner image). Interim (owner, 2026-11-16): `ci-runner-apply` resized to 0 by hand, recorded
  as drift.
- **Preventive action (DRAFT):** a scheduled check outside `apply.yml` that fails, and opens a
  KAN-60 finding, when the apply workflow is disabled or `main`'s head has no successful apply
  within a stated age.
- **Verification (DRAFT):** the check fails on a fixture with the workflow disabled and on one with
  an unapplied head, and passes once apply runs on `main`.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#85](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/85)
  (the finding); `GET /repos/Drecoder/sovereign-vpc-gcp/actions/workflows` (`apply.yml`
  `disabled_manually`); apply runs 41755822228 (last), none since; sovereign-vpc-gcp #47–#49 merge
  commits.
- **Status:** open.

## 2026-11-16: The agent diagnosed the runner outage from the code, not the live state

- **Rule:** read every red check's log; a failure that looks like the expected one is still read,
  because an assumed cause hides the real one (`AGENTS.md` → CI Rules).
- **Problem:** the handoff `claude/handoff-2026-11-16-b.md` said the plan runner "ran every other
  job of #50 and #51 until ~04:42Z" and that the outage "isn't a sizing problem", because the unit
  declares `size = 1`. No run supports the timeline: the last plan job finished 2026-11-12 01:18:32
  UTC, and every job of #50 and #51 that ran went to GitHub-hosted runners. The group was at 0. The
  owner's first queued action pointed at a VM serial log for a VM that did not exist.
- **Detection:** a person: the agent, in the next session, listing the runner name of every
  `sovereign-plan` job since 2026-11-01.
- **Root cause (DRAFT):** the diagnosis read declared state and inferred the timeline from which
  checks were green, without reading which runner ran each job or the group's live size.
- **Correction:** the next session corrected it with the owner (2026-11-16 ~07:55 UTC) before any
  change was made.
- **Preventive action (DRAFT):** a runner diagnosis cites the last job each runner ran (job history,
  `runner_name`) and the group's live target size; the queued-job-age metric (sibling finding) makes
  the state visible without inference.
- **Verification (DRAFT):** the next runner incident's record carries both citations.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#86](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/86)
  (the finding); job history for runs since 2026-11-01 (all `sovereign-plan` jobs with a
  `runner_name`); sovereign-vpc-gcp INC-008 timeline.
- **Status:** open.

## 2026-11-16: Dependabot cannot read the private central CI, so its run on main fails

- **Rule:** read every red check's log; callers pin the central workflow to a full commit SHA and
  repin through a reviewed pull request (`AGENTS.md` → CI Rules).
- **Problem:** on coqui-tts `main` (`ae43a6a`, the #18 merge), one of three Dependabot runs failed
  (check 133146961219). The github-actions updater could not fetch `Drecoder/sovereign-vpc-gcp` to
  check the caller's pins on `gates.yml` and `dependabot-auto-merge.yml`:
  `git_dependencies_not_reachable`. The other ecosystems succeeded. The same error has failed every
- **Detection:** a person: the agent, reading every check on each `main` before re-scoring the
  roadmap.
- **Root cause (DRAFT):** the central CI is a private repository, and Dependabot has no access to
  the owner's other private repositories. Its pins are meant to move only through reviewed repin
  PRs, so Dependabot has nothing to update there anyway. The 2026-11-11 triage treated it as a
  setting to
- **Correction (DRAFT):** in each consumer's `.github/dependabot.yml`, the github-actions entry
  ignores `Drecoder/sovereign-vpc-gcp/*`, with the reason written in (repins are reviewed PRs).
  Alternative for the owner: grant Dependabot access to the private repository.
- **Preventive action (DRAFT):** the central caller template carries the ignore, so every new
  consumer starts with it.
- **Verification (DRAFT):** the next Dependabot run on each consumer's `main` succeeds for
  github-actions.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#87](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/87)
  (the finding); aws-builder-agent Dependabot runs 40612975761 and 43078055981 (`Handled error
  whilst
- **Status:** open.

## 2026-11-16: The hand projection cut three sentences from F-0087's journal entry

- **Rule:** every finding is journaled as a compact post-mortem, and entries are added, never
  rewritten (`AGENTS.md` → Observability Rules).
- **Problem:** the journal entry for F-0087, merged in #88 (`f2985d4`), stops mid-sentence in three
  fields. **Problem** ends at "The same error has failed every", **Root cause** at "treated it as a
  setting to", and **Evidence** at "(`Handled error whilst". In the issue body of #87, each of those
  bullets goes on in indented continuation lines; the hand projection kept only each bullet's first
  line. The register row and the entries for F-0084, F-0085 and F-0086 are complete. #87 itself is
  intact.
- **Detection:** a person: the agent, reading the merged journal at the start of the next session,
  before building the projector.
- **Root cause (DRAFT):** the projection was a one-off script run by hand, with no test, and nothing
  compared the projected entry with its issue. The append-only check, the register check and
  markdownlint all passed, because a cut sentence is still valid Markdown and the heading still
  matches its row.
- **Correction:** this finding's journal entry restates F-0087's three cut fields in full, from #87;
  the F-0087 entry stays as merged, because entries are never rewritten. The register row of F-0087
  is unchanged. The three fields in full, from #87:
  - **Problem (F-0087):** on coqui-tts `main` (`ae43a6a`, the #18 merge), one of three Dependabot
    runs failed (check 133146961219). The github-actions updater could not fetch
    `Drecoder/sovereign-vpc-gcp` to check the caller's pins on `gates.yml` and
    `dependabot-auto-merge.yml`: `git_dependencies_not_reachable`. The other ecosystems succeeded.
    The same error has failed every weekly github-actions run on aws-builder-agent since 2026-10-28
    (runs 40612975761, 41751671110, 42936417351, 43078055981), on `gates.yml`. On 2026-11-11 it was
    triaged in the red-check survey as "Dependabot can't reach a private repo (an owner setting)"
    and went on a checklist as "turn on Dependabot private-repo access": no journal entry, no
    register row, no due date, so it was never closed and is now seen on a second repository.
  - **Root cause (F-0087, DRAFT):** the central CI is a private repository, and Dependabot has no
    access to the owner's other private repositories. Its pins are meant to move only through
    reviewed repin PRs, so Dependabot has nothing to update there anyway. The 2026-11-11 triage
    treated it as a setting to toggle, without a finding, so nothing tracked it.
  - **Evidence (F-0087):** aws-builder-agent Dependabot runs 40612975761 and 43078055981 (`Handled
    error whilst updating Drecoder/sovereign-vpc-gcp/.github/workflows/gates.yml:
    git_dependencies_not_reachable`); coqui-tts check run 133146961219, job log line `Handled error
    whilst updating Drecoder/sovereign-vpc-gcp/.github/workflows/dependabot-auto-merge.yml:
    git_dependencies_not_reachable`.
- **Preventive action (DRAFT):** KAN-60 slice 1's projector is built test first, with #87's body as
  a fixture: a bullet with continuation lines projects whole. A check refuses a projected entry
  whose text, with whitespace normalized, differs from its issue's bullets.
- **Verification (DRAFT):** the projector's test fails on the one-line-per-bullet behaviour and
  passes on the fix; re-projecting #87 reproduces the three full fields given below.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#89](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/89)
  (the finding); `docs/POC_JOURNAL.md` at `f2985d4`, the F-0087 entry; issue #87's body; PR #88.
- **Status:** open.

## 2026-11-16: A hand scale-in to zero killed four running CI jobs

- **Rule:** compute runs only when called, and CI failures are signals, not noise (`AGENTS.md` → IaC
  Rules, CI Rules).
- **Problem:** at about 09:02 UTC on 2026-11-16, `ci-runner-plan` was resized by hand to 0 while
  four runners held jobs. All four jobs failed within 42 s (09:02:07 to 09:02:49 UTC) when their VMs
  were deleted: the gates job of #55 (`ci-runner-plan-x994-d27f22`) and of #54
  (`ci-runner-plan-bnfq-9fba23`), and `Plan (dev)` of #53 (`ci-runner-plan-rbs4-205e3b`) and of run
  43818233175 (`ci-runner-plan-r533-7c9ccf`). Required checks went red for a reason unrelated to the
  code.
- **Detection:** a person: the agent, reading the red checks; GitHub reported the runners as lost.
- **Root cause (DRAFT):** hand resizing is the only way the pool scales (F-0034's containment), and
  a managed instance group deletes VMs without knowing whether a runner holds a job. Nothing checks
  that the pool is idle before scaling in.
- **Correction:** the four runs were re-run (attempt 2) and passed.
- **Preventive action (DRAFT):** #55's scaler never shrinks a pool while any of its runners is busy.
  Until #55 is live, a hand scale-in to 0 happens only after the `sovereign-plan` queued and
  in-progress counts both read 0.
- **Verification (DRAFT):** a designed-to-fail test in #55: a scale-in requested while a runner is
  busy leaves the target size unchanged.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#91](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/91)
  (the finding); sovereign-vpc-gcp runs 43834264138, 43828521071, 43821351066 and 43818233175
  (attempt 1 failed 09:02:07–09:02:49 UTC; attempt 2 passed); handoff
  `claude/handoff-2026-11-16-e.md`. Related: F-0034 and F-0084 (open; hand resizing is their
  containment), sovereign-vpc-gcp #55 (KAN-67).
- **Status:** open.

## 2026-11-16: The bake workflow merged three times without its real path running, and each run found the next defect

- **Rule:** a control counts only when its real path has run; read every red log (`AGENTS.md` → CI
  Rules).
- **Problem:** `bake-runner-image.yml` is started only by hand (`workflow_dispatch`), so no PR runs
  it. #51 merged without a run, and read the serial port after the VM stopped, so it could never
  succeed (runs 43836324036, 43838274590: `resource ... is not ready`). #56 polled while the VM ran
  but kept only the last read; checked by `bash -n` and a YAML parse, it failed with an empty copy
  and no reason (run 43840809177). #57 printed the read errors; its run (43879267488) had no read
  errors and still kept one blank line, because an empty last read replaced everything read before
  it. Four bakes, no image; the cause of the bake VM's power-off about 3 min after boot is still
  unknown.
- **Detection:** a person: the agent, reading each failed bake log.
- **Root cause (DRAFT):** a dispatch-only workflow has no PR-time execution, and the gates check its
  syntax only. Each fix was merged with "the real test is the next run", so production was the only
  test of the step's logic.
- **Correction:** sovereign-vpc-gcp #59 reads the serial port from the previous response's `next`
  offset and appends, so a late empty read loses nothing, and logs every read's size. Its step was
  run locally against a stub `gcloud` (success: image created; `BAKE_RESULT=failed`: no image,
  result shown).
- **Preventive action (DRAFT):** the bake's polling logic moves into a script with tests run by the
  gates on any PR that touches it: designed-to-fail cases for an empty final read, a missing
  `BAKE_RESULT=ok`, and a VM that never stops. A dispatch-only workflow merges only with such a test
  or a linked successful run.
- **Verification (DRAFT):** the test fails on #56's last-copy logic and passes on #59's; then a bake
  on `main` produces an image.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#92](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/92)
  (the finding); sovereign-vpc-gcp runs 43836324036, 43838274590, 43840809177, 43879267488; PRs #51,
  #56, #57, #59. Related: F-0052 (open; the baked image is its correction), F-0010 (proven; the fail
  side of the same class), sovereign-vpc-gcp #51, #56, #57, #59.
- **Status:** open.

## 2026-11-16: The central gate's Python path never ran on the Debian self-hosted pool

- **Rule:** every gate that applies runs and passes, and a skip is never a pass (`AGENTS.md` → CI
  Rules).
- **Problem:** `actions/setup-python` supports GitHub's Ubuntu images, not Debian 12. #55 was the
  first Python-touching PR whose gates ran on `ci-runner-plan`; its single gates job failed at
  `setup-python` and every Python step after it (run 43837740795). F-0039 named this cause on
  2026-11-11; its correction (an Ubuntu 24.04 runner image) was never made. Other gate steps may
  assume Ubuntu too: the bubblewrap pin is an Ubuntu package version. Not yet checked.
- **Detection:** a person: the agent, reading #55's red gates log.
- **Root cause (DRAFT):** the gates self-test runs only on hosted Ubuntu runners, so no change to
  the gates is exercised on the self-hosted pool. F-0039's correction had no ticket and no owner.
- **Correction:** sovereign-vpc-gcp #58 installs Python with a pinned uv 0.13.5 (sha256 from the
  owner) on self-hosted runners; its `python-self-hosted` self-test passed on the pool (run
  43842299596).
- **Preventive action (DRAFT):** the full single-job self-test runs on every self-hosted label in
  each gates PR, or hosted and self-hosted runners share one OS image.
- **Verification (DRAFT):** the self-hosted self-test fails on an Ubuntu-only step before its fix
  (designed to fail), then passes.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#93](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/93)
  (the finding); sovereign-vpc-gcp run 43837740795 (#55); run 43842299596 (#58); F-0039's journal
  entry. Related: F-0039 (open; recorded on 2026-11-11 that the Debian 12 runner has no Python 3.12
  for `setup-python`), sovereign-vpc-gcp #55, #58.
- **Status:** open.

## 2026-11-16: The agent pushed a workflow with a trigger GitHub Actions does not have

- **Rule:** check behaviour against the platform's documentation before relying on it (`AGENTS.md` →
  CI Rules).
- **Problem:** #55's first push of `.github/workflows/runner-scaler.yml` used `on: workflow_job`, a
  webhook event that is not a GitHub Actions trigger. GitHub rejected the file (run 43834216309
  failed in 0 s). The push was corrected to `workflow_run`.
- **Detection:** a control: GitHub's workflow parser.
- **Root cause (DRAFT):** the agent wrote the trigger from memory, without the GitHub docs or a
  workflow linter. Nothing lints workflow files before push or in the gates.
- **Correction:** #55 uses `workflow_run` on plan and apply plus a 5-minute schedule.
- **Preventive action (DRAFT):** a pinned actionlint runs in the gates on every change under
  `.github/workflows/`, and in the agent's pre-push.
- **Verification (DRAFT):** actionlint rejects a fixture workflow with `on: workflow_job` (designed
  to fail) and passes the corrected file.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#94](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/94)
  (the finding); sovereign-vpc-gcp run 43834216309; PR #55's commit history. Related: F-0086 (open;
  also acted on an assumption instead of checking), sovereign-vpc-gcp #55.
- **Status:** open.

## 2026-11-16: An agent's local test ran a download the owner had stopped

- **Rule:** an agent acts only within what the owner approves (`AGENTS.md` → Agent Rules).
- **Problem:** while #58 was being built, the owner stopped the uv download, and a local test step
  then ran uv anyway. The step ran inside an `if ( … )` condition, where bash ignores `set -e`, so
  the failed step did not stop the script. The session did not record the commands or times, only
  the outcome (handoff `claude/handoff-2026-11-16-e.md`, item 5).
- **Detection:** a person: the owner.
- **Root cause (DRAFT):** `set -e` does not apply to commands in a condition (`if`, `&&`, `||`), so
  an earlier failure, here the stopped download, does not stop the script. The test had no explicit
  check that the download had succeeded before running the binary.
- **Correction:** the step runs in `bash -c`, so `set -e` applies inside it.
- **Preventive action (DRAFT):** scripts the agent writes check each prerequisite explicitly (exit
  status and checksum) before using what it produced, and never rely on `set -e` inside a condition;
  a ShellCheck rule or test case covers `set -e` under `if`.
- **Verification (DRAFT):** a test where the download step fails shows the script stops before
  running the binary (designed to fail).
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#95](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/95)
  (the finding); handoff `claude/handoff-2026-11-16-e.md`, item 5; PR #58. The session kept no
  command log; this gap is part of the finding. Related: F-0046 (open; the agent acts through the
  owner's credentials), sovereign-vpc-gcp #58.
- **Status:** open.

## 2026-11-16: An agent commit was authored as the owner because the agent copied the last commit's author

- **Rule:** agents author changes under their own identity, never the person's (`AGENTS.md` → Agent
  Rules, Security Rules).
- **Problem:** the agent created sovereign-vpc-gcp commit `cd8f210` with `-c user.name/user.email`
  taken from `git log -1`, the owner's merge commit, so it was authored as the owner, though the
  clone's configured identity is `Claude <noreply@anthropic.com>`. It was pushed and #59 opened on
  it at 13:54 UTC; the agent noticed, re-authored it (`abb6e15`) and force-pushed within about a
  minute. Plan run 43880298759 started on the wrong commit and was cancelled.
- **Detection:** a person: the agent, comparing the author with earlier agent commits.
- **Root cause (DRAFT):** the agent overrode the configured identity with a value read from history
  instead of trusting the configuration. Nothing checks commit authors on agent pull requests.
- **Correction:** #59 now has one commit, authored as Claude.
- **Preventive action (DRAFT):** the agent never sets `user.name`/`user.email` on the command line.
  Until KAN-69, a gate on pull requests marked agent-authored refuses any commit whose author is not
  the agent identity.
- **Verification (DRAFT):** the gate fails on `cd8f210` (designed to fail) and passes on `abb6e15`.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#96](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/96)
  (the finding); sovereign-vpc-gcp commits `cd8f210` and `abb6e15`; runs 43880298759 (cancelled) and
  43880340573; PR #59. Related: F-0046 (open, same fingerprint, so not a `recurs`; this is a new
  path to it), KAN-69, sovereign-vpc-gcp #59.
- **Status:** open.

## 2026-11-16: F-0039's root cause explained only the last three of sixteen failed applies

- **Rule:** read every red check's log (`AGENTS.md` → CI Rules).
- **Problem:** F-0039 gives the cause of every failed apply since October as two defects in the
  apply's gates call, read from run 41755822228 (#38). That holds for applies #22–#24 only (#35,
  #36, #38: the gates job failed). The earlier failures had passing gates and failed in `Apply
  (dev)` itself, with two other causes: (1) applies #9–#13 (#4, #12, #10, #11, #14; 2026-10-23 to
  10-26): `Error creating RegionBackendService ... Balancing mode must be CONNECTION for an INTERNAL
  backend service`, fixed by #16; (2) applies #14–#21 (#16 to #32; 2026-10-26 to 10-29): `Permission
  'iam.serviceAccounts.create' denied` creating `ollama-gpu-bench` on `sovereign-vpc-488522`. #38
  moved that account into the human-applied identity unit and #39 (open) points the bench unit at
  it; whether the identity unit has been applied is not known. The first apply after `apply.yml` is
  re-enabled will roll out every change merged since 2026-10-23.
- **Detection:** a person: the agent, reading every failed apply on 2026-11-16 after the owner
  shared the `dev` deployments page.
- **Root cause (DRAFT):** the 2026-11-11 diagnosis read the newest failed run only; the failure
  streak's first run and the points where the error changed were not read.
- **Correction:** this finding records the two missing causes; F-0039's entry stays as written.
- **Preventive action (DRAFT):** a repeated failure is diagnosed from the first run of the streak
  and every run where the error changes, not the latest only. Before `apply.yml` is re-enabled: the
  identity unit is applied by hand, #39 is merged, and a plan on `main` shows no service-account
  creation by `ci-apply`.
- **Verification (DRAFT):** the first apply after re-enabling succeeds; the failed-apply alert
  planned in F-0039 fires on a designed-to-fail apply.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#97](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/97)
  (the finding); sovereign-vpc-gcp apply runs 40003137967, 40284222436, 40284655716, 40286088966,
  40364496131 (balancing mode); 40370266410 to 40801232217 (eight runs, IAM denied); 40875507651,
  40875694344, 41755822228 (gates); PRs #16, #38, #39. Related: F-0039 (open; the entry this
  corrects), F-0085 (apply disabled), F-0086 (same class: diagnosis without full evidence),
  sovereign-vpc-gcp #38, #39.
- **Status:** open.

## 2026-11-16: Two of the harness's first conformance cases could not fail on the defects they named

- **Rule:** a control counts as proven only with a designed-to-fail case (`AGENTS.md` →
  Observability Rules; Test Quality Rules).
- **Problem:** the first draft of the adaptive harness's test design (KAN-47) passed all its own
  checks. Each designed-to-fail case was caught, and each got through with its checks switched off.
  Still, two defects in the reference checker went undetected: allowing the within-row adaptations
  (`change_model_rung`, `reorder_work`) when the table cannot decide, and flattening retrieval
  precedence so a person's decision no longer outranked verified evidence. No case exercised row 0
  with one of those actions, and no retrieval case put a person's decision against a verified record.
- **Detection:** a control: 24 defects seeded by hand into `harness_reference.py`, each run against the
  suite. 22 were caught and 2 survived.
- **Root cause:** the proof showed that each case depends on its check, not that each part of the
  standard has a case. A check can be covered on one branch while another branch of the same rule has
  no case.
- **Correction:** `HD-057` (row 0 with a rung change) and `RT-006` (a person's decision, then verified
  evidence, then a claim). The re-run killed both survivors, plus one more mutant that removes the
  decision tier alone: 25 of 25 caught.
- **Preventive action:** the test design records the mutation run alongside the proof
  (`tests/contracts/harness_conformance/README.md` §3). A change to the reference is mutated again
  before its cases are trusted.
- **Verification:** the 25 mutants, each failing `test_harness_conformance.py`; the suite passes on the
  unmutated reference. Host Python with the toolchain image's pins (`jsonschema==4.26.0`,
  `rfc3339-validator==0.1.4`). Provisional until the contract job re-runs it in the image.
- **Evidence:** `schemas/examples/harness/vectors.json` (`HD-057`, `RT-006`); `harness_reference.py`;
  KAN-47.
- **Status:** fixed.

## 2026-11-16: Fourteen fixed findings had no ticket, and a Done ticket sat over an open finding

- **Rule:** every finding is tracked to closure (`AGENTS.md` → Observability Rules); now also
  `AGENTS.md` → Work Tracking Rules, added with this entry: all work, development and CAPA alike,
  is a board ticket on one workflow, and Done means merged and verified.
- **Problem:** the register and the board disagreed in two ways. First, 14 findings were fixed with
  no board ticket at all: F-0001 to F-0005, F-0009, F-0011, F-0017, F-0020, F-0025, F-0026, F-0044,
  F-0049 and F-0089. Their work, two critical CVEs among it, never showed on the board. Second,
  KAN-3 ("F-0012: Move the GCP runner project into the organization") is Done, while the register
  still has F-0012 open (high, due 2026-11-28). Also, KAN-84, KAN-87, KAN-40, KAN-46 and KAN-58 stayed
  open after their work merged; they were moved to Done on 2026-11-16.
- **Detection:** a person: the owner, asking whether fixed findings had reached the board's Done
  column, during the 2026-11-16 re-verification of every open item.
- **Root cause (DRAFT):** no rule linked a finding to a ticket. Findings were journaled and
  registered as the playbook requires; tickets were opened for some by hand, and neither side was
  checked against the other.
- **Correction:** the Work Tracking Rules, and the board's columns in
  `07_SoftwareFactory/01_Software_Factory.md` §3. The Done tickets for the 14 findings, and the F-0012 / KAN-3
  disagreement, are resolved on the owner's word.
- **Preventive action (DRAFT):** a deterministic drift check in the journal workflow, like KAN-57
  for incidents: every register row names its ticket, and the check fails on a row with none or a
  ticket whose status disagrees. The ticket field needs a `findings_register.v3` (contracts evolve by
  version, never by edit).
- **Verification (DRAFT):** the check fails on a register row with no ticket (designed to fail) and
  passes once every row names a ticket whose status matches.
- **Evidence:** the 2026-11-16 Jira query for capa and finding labels (KAN-1, KAN-3, KAN-84 to
  KAN-89); `docs/FINDINGS_REGISTER.json` on main at `fa47404`; the Features Map,
  <https://claude.ai/artifact/NpwCvBoUaFQ6KPqoUaPZr5>.
- **Status:** open.

## 2026-11-17: The inference VMs run as the CI runner's identity, which can read the GitHub App key

- **Rule:** each workload gets its own identity, scoped to its job (`AGENTS.md` → Security Rules);
  now also `SEC-014`, added with this entry: no compute outside the CI runner unit runs as the
  runner's identity.
- **Problem:** the inference instance template `ollama-inference-20261023185414177600000001`
  (project `sovereign-vpc-488522`) runs as `ci-runner-vm`, which holds
  `roles/secretmanager.secretAccessor` on the runner GitHub App key secret
  (`modules/identity/main.tf:198`). Any inference VM can read that key through its metadata token.
  The identity module's own comment (lines 158-161) keeps the GPU bench VMs off this identity for
  exactly that reason; the main inference unit still passes `runner_sa_email`
  (`live/dev/gcp/inference/terragrunt.hcl:39`). It was not only latent: KAN-30 confirmed on
  2026-11-03 that the running inference VM (created 2026-10-23 with `min_size = 1`, INC-006) used
  this identity. Secret read logging was off, so whether the key was read cannot be shown. On
  2026-11-16 the group was at zero and no inference VM was running.
- **Detection:** a person. The owner first confirmed the running VM's account on 2026-11-03
  (KAN-30). On 2026-11-16 the owner listed instances and templates (`--filter="name~^ollama-"`),
  at the agent's request while checking sovereign-vpc-gcp #39, and the agent read the runner
  identity's grants (Playbook issue #103).
- **Root cause:** creating a dedicated service account is IAM, which `ci-apply` cannot do, so the
  inference unit reused the runner's account. When #38 moved the GPU bench's account into the
  human-applied identity unit, the main inference unit was not moved with it. The finding then sat
  on KAN-30 for 14 days with no journal entry or register row, so production readiness never
  counted it.
- **Correction:** containment: the runner GitHub App key was rotated on 2026-11-16; every old key
  was deleted and Secret Manager version 1 disabled. Fix (KAN-30, in two steps): an
  `ollama-inference` service account in the identity unit, beside `ollama-gpu-bench`, with only
  log and metric writer roles, which `ci-apply` may attach. The owner applies the identity unit.
  Then `live/dev/gcp/inference` points at it, and the apply pipeline rolls a new template.
- **Preventive action:** `SEC-014`, a plan-time check that refuses any instance or instance
  template outside the runners unit that runs as `ci-runner-vm`. It is committed with a
  designed-to-fail fixture, run in the gates self-test, then wired into every unit's plan.
- **Verification:** the same `instance-templates list` shows no `ollama-*` template on
  `ci-runner-vm`; the check fails on its fixture and passes on `main`.
- **Evidence:** the owner's command output, 2026-11-16 13:28 CT; KAN-30 comments of 2026-11-03 and
  2026-11-05; `modules/identity/main.tf:158-161`, `:198-199`;
  `live/dev/gcp/inference/terragrunt.hcl:39`; sovereign-vpc-gcp #39 (the GPU bench only); Playbook
  issue #103; severity confirmed by the owner on 2026-11-17.
- **Status:** open.

## 2026-11-17: The CI identity provider's trust condition pinned the owner ID and repository for PR plan jobs only, so apply and scaler tokens matched on their subject alone

- **Rule:** Workloads and agents use short-lived federated identity only, and trust policies pin
  repo, branch and environment (`AGENTS.md` → Security Rules). The owner-ID pin
  (`assertion.repository_owner_id`) exists so that a repository of the same name under another
  account can never mint a token.
- **Problem:** sovereign-vpc-gcp #55 (KAN-67, agent-authored) added the scaler subject to the
  provider's `attribute_condition` by joining the subject alternatives with `||` without brackets.
  CEL binds `&&` tighter than `||`, so the applied condition read `(owner && repository && sub ==
  pull_request) || (sub == environment:dev && ref == main) || (sub == ref:refs/heads/main &&
  job_workflow_ref == runner-scaler.yml@main)`. The owner-ID and repository pins covered only the PR
  plan subject. The apply subject (`ci-apply`, the highest-privilege CI identity) and the scaler
  subject matched on `sub` alone. `sub` embeds `Drecoder/sovereign-vpc-gcp`, so exploiting it needed
  that name held by another account, which is exactly what the owner-ID pin is there to refuse. Live
  from the owner's identity apply at 11:05 CT to the fixed apply at 11:56 CT on 2026-11-17 (about 51
  minutes). Scheduled scaler runs in that window authenticated on `sub` alone (run 44134492613 got
  past token exchange).
- **Detection:** a person: the agent read the rendered condition in the owner's `terragrunt apply`
  output at 11:05 CT and saw the precedence. No control caught it: the identity unit is applied by
  hand and no CI job plans it, and #55's PR review passed it.
- **Root cause:** The identity unit is hand-applied and is not in `scripts/ci/terragrunt-units.sh`,
  so no CI plan ever renders its `attribute_condition`, and no check read the rendered string (as
  F-0097: nothing reads what this unit renders). #55's PR body asked for close review of the trust
  condition, but review is not a check; the module's source joined two lists, and the precedence is
  visible only in the rendered string.
- **Correction:** sovereign-vpc-gcp #64 wraps the subject alternatives in `format("(%s)", join(" ||
  ", ...))`. The owner merged it, planned the identity unit on main (0 to add, 1 to change, 0 to
  destroy: only `attribute_condition`), and applied that saved plan at 11:56 CT.
- **Preventive action:** `scripts/ci/check_wif_condition.py` reads the plan JSON and refuses any
  provider whose condition has a top-level `||` or lacks top-level owner-ID and repository pins; no
  provider in the plan fails closed. The owner runs it on every identity plan before applying
  (`terragrunt show -json tfplan | py -3 -I ../../../../scripts/ci/check_wif_condition.py`). A
  module-source test in CI (`test_module_brackets_the_subject_alternatives`) fails if the brackets
  are removed. KAN-113 adds the guard that the plan is made from `origin/main`.
- **Verification:** Designed to fail: the live condition string, copied from the 11:05 apply output,
  is refused; the module-source test fails on main before #64 (1 failed, 10 passed) and passes with
  it (11 passed); CI on #64 green (Gates, Gates verdict, Plan (dev)). On the real plan the check
  printed `PASS: google_iam_workload_identity_pool_provider.github` (11:56 CT). After the apply, the
  scaler subject authenticated under the fixed condition (run 44142675529, 17:57Z, success). Not yet
  proven with a real token: the apply subject (the apply workflow is disabled, F-0085) and the PR
  plan subject (next Plan (dev) run on #61 or #62). One gap in the check itself was found before
  use: it refused #62's new `agent_pr` provider, which pins repositories with `assertion.repository
  in [...]`; #62 fixes it test-first (2 failed, then 39 passed; 6 of 8 hand mutants killed, the 2
  survivors each equivalent alone and killed together).
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#110](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/110)
  (the finding); Drecoder/sovereign-vpc-gcp#55 (introduced), Drecoder/sovereign-vpc-gcp#64 (fix,
  merge `21c63f8`), Drecoder/sovereign-vpc-gcp#62 (check extended); the owner's apply output at
  11:05 and 11:56 CT, 2026-11-17; scaler runs 44134492613 (17:13Z, token exchange passed on `sub`
  alone, then failed on the missing `SCALER_SA`) and 44142675529 (17:57Z, after the fix). Ticket
  KAN-67. CEL precedence: cel-spec `doc/langdef.md` (conditional AND binds tighter than conditional
  OR).
- **Status:** open.

## 2026-11-17: The hand-applied identity unit was planned three times from code other than the intended code, and only a count comparison noticed

- **Rule:** Every failure and near miss gets a record (`AGENTS.md` → Observability Rules). IAM
  changes take the highest-scrutiny path, decided from the plan JSON (`AGENTS.md` → Agent Rules →
  Fail closed).
- **Problem:** The identity unit is applied by hand from the owner's checkout. On 2026-11-17 its
  plan was made three times from code other than what was meant to be applied: at 10:45 CT from a
  checkout behind `origin/main` (0 changes; #38's `ollama-gpu-bench` resources were never created),
  and at 11:14 and 11:26 CT from `main` before #64 had merged ("No changes" where 0 to add, 1 to
  change, 0 to destroy was expected). Each saved plan was applied. All three were harmless only
  because state matched the old code. Had state been ahead of the checkout, the same steps would
  have planned and applied deletions of live IAM, with no CI no-destroy gate in the path.
- **Detection:** a person: each time, the agent compared the plan's count with the count it had told
  the owner to expect. No check compares what is checked out with what should be applied.
- **Root cause (DRAFT):** (DRAFT) The hand-apply procedure is a sequence of commands with no
  precondition: nothing refuses a plan made from a checkout that is behind `origin/main`, or from
  `main` before the change it is meant to apply has merged. The expected count lives only in the
  agent's message to the owner, not in anything the commands check.
- **Correction (DRAFT):** (DRAFT) Each run was re-done from a fresh `git pull` once the intended
  change was on `main`; the 11:56 CT plan matched the expected 0/1/0 and the condition check printed
  PASS before it was applied.
- **Preventive action (DRAFT):** (DRAFT) KAN-113: the hand-applied units refuse to plan or apply
  unless HEAD equals `origin/main` after a fetch and the tree is clean (a Terragrunt `before_hook`
  or a wrapper), with designed-to-fail cases (a stale checkout, a dirty tree, a detached HEAD). The
  rollout steps state the expected count for the owner to compare.
- **Verification (DRAFT):** (DRAFT) The guard refuses a checkout one commit behind `origin/main` and
  a dirty tree in its fixtures, and passes on a clean, current `main`.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#111](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/111)
  (the finding); The owner's terminal output, 2026-11-17 at 10:45, 11:14, 11:26 and 11:56 CT;
  claude/handoff-2026-11-17-b.md step 6 (the 10:45 near miss); Drecoder/sovereign-vpc-gcp#64 (the
  change the 11:14 and 11:26 plans lacked). Ticket KAN-113.
- **Status:** open.

## 2026-11-17: CI never runs the CAPA projector's check, so F-0100 was written by hand under an ID that does not match its issue

- **Rule:** Every finding is journaled and tracked in the register (`AGENTS.md` → Observability
  Rules); the projector (KAN-60 slice 1) makes each `capa` issue its entry and row, keyed by the
  issue number, so the two cannot drift from the issue.
- **Problem:** Issue #103 was journaled by hand in Playbook #108 as F-0100, while the projector keys
  a finding by its issue number (F-0103). Running `capa_project.py` over every `capa` issue
  therefore re-projects #103 as a duplicate entry. F-0100 is now cited as an ID by SEC-014,
  sovereign-vpc-gcp #61 and KAN-30, so it cannot be renumbered. The projector's `--check` (exit 1
  when an issue is unprojected) exists but no workflow runs it, so nothing refused the hand-written
  row. F-0098 and F-0099 were also written by hand, with IDs taken from pull request numbers.
- **Detection:** a person: the agent ran the projector for #110 and #111 and it projected F-0103;
  the duplicate was reverted before any commit.
- **Root cause (DRAFT):** (DRAFT) The projector is run by hand and its `--check` is not in
  `journal.yml`, so a hand-written entry passes every check that does run (append-only, register,
  Kappa). The rule that an issue's number is its ID is stated only in the projector's docstring.
- **Correction (DRAFT):** (DRAFT) The owner decides how #103 is linked to F-0100 without
  renumbering: (a) the projector treats an issue as projected when a row names it; (b) a reviewed
  alias list; or (c) `capa` is removed from #103 with a comment. Until then, projection runs on the
  issue list without #103, stated in the PR.
- **Preventive action (DRAFT):** (DRAFT) `journal.yml` runs `capa_project.py --check` on every pull
  request and daily, with a designed-to-fail case (a `capa` issue with no row fails).
- **Verification (DRAFT):** (DRAFT) The check fails on a fixture with an unprojected issue and
  passes on `main` once the #103 link is in place.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#112](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/112)
  (the finding); Drecoder/Engineering_Excellence_Playbook#103 (the issue),
  Drecoder/Engineering_Excellence_Playbook#108 (the hand-written F-0100);
  `tests/journal/capa_project.py` lines 215-227 (ID = issue number); `.github/workflows/` (no
  workflow calls the projector). Ticket KAN-114.
- **Status:** open.

## 2026-11-18: The agent-ddi-harness daily mutation run crashed on shard 0 two days running, so the full mutation count was never recorded

- **Rule:** A passing suite counts only if its tests could fail, and mutation score is tracked with
  a floor; a flaky test is a defect, rerun once at most (`AGENTS.md` → Test Quality Rules). The
  platform instruments itself: a failure found by a person looking is a finding in itself
  (`AGENTS.md` → Observability Rules).
- **Problem:** The scheduled `ci` workflow in Drecoder/agent-ddi-harness failed on 2026-11-17 (run
  44058010609) and 2026-11-18 (run 44278562042) the same way: shard 0 of the full mutation run
  raised `BlockingIOError: [Errno 11] Resource temporarily unavailable` inside `run_mutants(...)`
  after about 54 and 56 minutes, shards 1 to 3 passed, and the job that computes the complete count
  was skipped. The harness has no full-population mutation score for either day.
- **Detection:** a person: the daily Features Map sync (KAN-94) read the run on 2026-11-18. Nothing
  alerted on the first failure; a red scheduled run notifies no one.
- **Root cause (DRAFT):** Not reproduced. Errno 11 (EAGAIN) when starting a process or thread
  suggests shard 0 reaches a process or thread limit (the container's pids limit or RLIMIT_NPROC),
  for example because mutant subprocesses that time out are not reaped. File-descriptor exhaustion
  would raise Errno 24, not 11. Shard 0 may hold the slowest mutants, which would explain why only
  it fails.
- **Correction (DRAFT):** Reproduce shard 0 in the pinned image while sampling the process count;
  reap or bound the mutant workers at the source.
- **Preventive action (DRAFT):** KAN-116: a designed-to-fail case that runs the mutant runner under
  a low process limit and shows it degrades without crashing; a failed scheduled run raises an alert
  instead of waiting to be read.
- **Verification (DRAFT):** The designed-to-fail case fails before the fix and passes after; two
  consecutive scheduled runs finish all four shards and publish the complete count.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#115](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/115)
  (the finding); [run
  44058010609](https://github.com/Drecoder/agent-ddi-harness/actions/runs/44058010609) and [run
  44278562042](https://github.com/Drecoder/agent-ddi-harness/actions/runs/44278562042) (job
  134712896594, log line `BlockingIOError: [Errno 11] Resource temporarily unavailable`). Ticket
  KAN-116.
- **Status:** open.

## 2026-11-17: Five of the seven sovereign-vpc-gcp units plan and apply without a committed provider lock file

- **Rule:** Pin every input: packages by exact version in a committed lockfile (`AGENTS.md` → Supply
  Chain Rules).
- **Problem:** On main (checked 2026-11-18), only `live/dev/gcp/inference` and
  `live/dev/gcp/inference-gpu-bench` commit `.terraform.lock.hcl`. `live/_bootstrap/gcp/identity`,
  `live/_bootstrap/gcp/state`, `live/dev/gcp/network`, `live/dev/gcp/runners` and
  `live/dev/gcp/observability` do not. On 2026-11-17 the owner's checkout held untracked lock files
  for identity, runners, observability and `modules/observability`, so the day's hand applies of
  identity, runners and observability used provider versions resolved on the laptop, not a reviewed
  pin.
- **Detection:** a person: the agent saw the untracked lock files in the owner's `git status` during
  the 2026-11-17 applies. No gate checks that a unit commits its lock file.
- **Root cause (DRAFT):** The units were added without their lock files, and the central gates check
  lockfiles for package managers but not for Terraform providers, so nothing failed.
- **Correction (DRAFT):** Generate each unit's lock file in the pinned toolchain image for
  linux_amd64 and the owner's platform, and commit them in one change whose plans show no provider
  change.
- **Preventive action (DRAFT):** KAN-117: a gate check that fails a unit with a `terragrunt.hcl` and
  no committed lock file, shown to fail on a fixture first.
- **Verification (DRAFT):** All seven units commit a lock file on main, and the check fails on its
  fixture and passes on main.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#116](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/116)
  (the finding); `gh api repos/Drecoder/sovereign-vpc-gcp/git/trees/main?recursive=1` on 2026-11-18
  (lock files in two of seven units); claude/handoff-2026-11-17-d.md, Next step 5 (the four
  untracked lock files). Ticket KAN-117.
- **Status:** open.

## 2026-11-17: The runner scaler keeps idle VMs up while any job runs, holding three VMs for one job

- **Rule:** Compute runs only when called: CI runners are at zero when no work is queued
  (`AGENTS.md` → IaC Rules; `03_InfrastructureZone/05_Cost.md` §3a).
- **Problem:** The elastic plan pool (sovereign-vpc-gcp #55, live since 2026-11-17) does not shrink
  while any job is running. On 2026-11-17 from 17:29 to 17:43Z it held three VMs for one job, about
  two idle VMs for fourteen minutes.
- **Detection:** a person: the agent watched the pool during the first scaler runs on 2026-11-17. No
  metric counts idle VM-minutes.
- **Root cause (DRAFT):** To keep F-0091's guarantee (never remove a busy VM), the scaler treats the
  pool as one unit and scales in only when the whole pool is idle, instead of deleting the idle
  instances by name.
- **Correction (DRAFT):** None yet; the cost is bounded by the length of the longest running job.
- **Preventive action (DRAFT):** KAN-118: the scaler deletes only instances whose runner is not
  busy, never by resizing the group, with designed-to-fail cases (a busy VM is never deleted; an
  idle VM above the queue's need is), and emits idle VM-minutes as a metric.
- **Verification (DRAFT):** A run shows the pool shrinking to the queue's need while a job is still
  running, with no job killed, and the idle VM-minutes metric drops.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#117](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/117)
  (the finding); claude/handoff-2026-11-17-d.md and the owner's TODO (3 VMs for 1 job, 17:29 to
  17:43Z on 2026-11-17); Drecoder/sovereign-vpc-gcp#55. Ticket KAN-118.
- **Status:** open.

## 2026-11-23: GitHub Actions billing stopped every private-repository job twice in one week, and nothing warns before the included minutes or the spending limit run out

- **Rule:** The platform instruments itself: CI is a service, and its failures are metrics with
  alerts; a failure found by a person looking is a finding in itself (AGENTS.md → Observability
  Rules). Every project has a budget with alerts at 50%, 90% and 100%, routed with an owner and a
  runbook (03_InfrastructureZone/05_Cost.md §3).
- **Problem:** Three times, GitHub refused to start any private-repository Actions job, CI and the
  runner scaler included, so the factory could not verify or deliver anything:
  1. 2026-11-20 10:34Z to 2026-11-23 15:29Z (about 3 days). GitHub Pro's 3,000 included minutes ran
  out with a $0 spending limit. The runner scaler failed about 550 times in a row. No alert reached
  the owner. 2. 2026-11-25 05:56Z and 06:01Z: two event-triggered runner-scaler runs (45557017664,
  45557549470) refused with the same billing annotation, found afterwards in run history
  (2026-11-26). 3. 2026-11-26 from 10:20Z, still open at 17:39Z. Every scheduled runner-scaler run
  since 10:20Z failed (8 runs); the last success was 09:20Z. GitHub's annotation on each: "The job
  was not started because recent account payments have failed or your spending limit needs to be
  increased."
- **Detection:** 1. A person: the owner, after about 3 days. 2. A control: the scaler-silence alert
  added by sovereign-vpc-gcp #66 ("CI: the runner scaler has written no data for 120 minutes",
  condition "no queued-age data") emailed the owner at 11:26Z, about 2 hours after the last good
  run. That alert detects the outage after it starts; nothing warns before it.
- **Root cause (DRAFT):** Actions spend has no budget and no warning: the account runs on the plan's
  included minutes with a $0 spending limit, and no signal reports minutes used or a failed payment
  before GitHub refuses jobs. The scaler and gate jobs that run on GitHub-hosted runners consume
  those minutes, so the limit is reached as part of normal operation.
- **Correction (DRAFT):** The owner fixes billing (the failed payment, or a spending limit above $0)
  and confirms by a green runner-scaler run and the scaler-silence incident closing. Billing
  settings are the owner's; the agent changed none.
- **Preventive action (DRAFT):** A spend warning before the cutoff, in line with Cost §3: alerts on
  Actions usage at 50%, 90% and 100% of the included minutes or the chosen limit, routed to the
  owner. The smallest form is GitHub's own billing budget and usage email, set by the owner, with no
  new service. Separately, the scale-to-zero assessment (Product Owner PBI, 2026-11-26) reduces the
  hosted minutes the scaler spends while idle. The scaler-silence alert stays as the detection after
  the fact.
- **Verification (DRAFT):** Pending: billing resolved; a green runner-scaler run and the
  scaler-silence incident closed (restored operation); native GitHub spend notifications at 50%, 90%
  and 100% configured, read back, and shown to notify (or why one can't be triggered, recorded).
  Remaining risk recorded at closure. Ticket KAN-127.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#131](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/131)
  (the finding); - 2026-11-26: runner-scaler runs 45800334969 (10:20Z, first failure) through
  45866643860 (17:18Z), each with the billing annotation above and 0 steps run; run 45791097613
  (09:20Z, last success); the Cloud Monitoring scaler-silence incident, start 2026-11-26 11:26Z,
  project sovereign-vpc-488522, pool apply.
  - 2026-11-20 to 23: the owner's billing fix; runner-scaler green from run #1029; sovereign-vpc-gcp
    #66 (hourly sweep, silence alert 30 to 120 min); Software Factory project doc
    claude/handoff-2026-11-23.md.
  - Ticket KAN-127.
- **Status:** open.

## 2026-11-24: Genesis's GCP governance module declares two org policies twice

- **Rule:** Each org-policy constraint is set once per scope, and governance is generated from the
  vendored baseline, not hand-written (`AGENTS.md` → Governance Rules).
- **Problem:** `modules/governance/gcp` sets `constraints/gcp.resourceLocations` twice
  (`data_residency`, `location_restriction`) and `constraints/gcp.restrictNonCmekServices` twice
  (`restrict_non_cmek_services`, `require_cmek`). One org or folder holds one policy per constraint,
  so an apply would collide or the last write would silently win.
- **Detection:** a person: the agent, reading the module while fixing its TFLint failure on Genesis
  #7 (commit 663650f). KAN-76's 11-16 audit also named the duplicate `resourceLocations`.
- **Root cause (DRAFT):** The policies were hand-written across files with literal constraint
  strings, and nothing checks that a constraint appears once per module.
- **Correction (DRAFT):** None yet. One resource per constraint, chosen from the vendored baseline,
  in its own reviewed change, dry run first (KAN-76).
- **Preventive action (DRAFT):** A deterministic check that fails when two
  `google_organization_policy` resources in one module share a constraint. Since 663650f every
  policy reads the registry locals, which makes the check simple.
- **Verification (DRAFT):** The check fails on the current module and passes after the correction.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#122](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/122)
  (the finding); Drecoder/Genesis#7 at 663650f:
  `modules/governance/gcp/org_policy_data_protection.tf`, `org_policy_security_baseline.tf`. Ticket
  KAN-76.
- **Status:** open.

## 2026-11-24: Genesis's required checks pass with no SAST and without the Gates verdict

- **Rule:** A required check proves its control ran, and a merge needs the gates' overall verdict
  (`AGENTS.md` → CI Rules; `00_UniversalStandards/15_Central_CI.md`).
- **Problem:** Genesis ruleset 26828926 requires only `Secret scanning (SEC-010)`, `SAST (Semgrep)`
  and `HCL gates`, not `Gates verdict`, so a PR can merge with the Go and Trivy gates red (run
  45513890489). The central Semgrep job runs only for TypeScript or Python stacks, so on a Go and
  HCL repository it is skipped, and GitHub counts a skipped required check as passed: Genesis's
  required SAST passes with no SAST run.
- **Detection:** a person: the agent, reading the ruleset and the check runs of Genesis #7 on
  2026-11-24.
- **Root cause (DRAFT):** The ruleset's required checks predate the Gates verdict job; Semgrep's
  stack condition doesn't cover Go or HCL; nothing flags a required check that was skipped.
- **Correction (DRAFT):** None yet. Owner: require `Gates verdict` in the Genesis ruleset. For SAST
  on Go and HCL repositories, run Semgrep for those stacks or make the verdict fail when a required
  control was skipped.
- **Preventive action (DRAFT):** A consumer check, in the same sweep as `rulesets-f0038.sh`, that
  every factory ruleset requires the verdict.
- **Verification (DRAFT):** A Genesis PR with any gate red cannot merge.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#123](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/123)
  (the finding); `GET /repos/Drecoder/Genesis/rulesets/26828926`; sovereign-vpc-gcp `gates.yml` at
  d4a57a5 (the `semgrep:` job); Drecoder/Genesis#7 run 45513890489. Ticket KAN-71.
- **Status:** open.

## 2026-11-24: Three agent pull requests were opened under the owner's account

- **Rule:** Agents open pull requests as their own GitHub App, never the owner's account, so every
  agent PR reaches the owner for review (KAN-69; F-0046, F-0096).
- **Problem:** On 2026-11-24 the agent opened Drecoder/Engineering_Excellence_Playbook#121 (and the
  superseded #120), Drecoder/Genesis#18 and Drecoder/private-agent-ddi-harness#1 over REST with the
  owner's credentials, labelled Agent-authored, because those repositories cannot use the
  ddi-factory caller. Earlier precedent was treated as authorization. The owner's decision:
  precedent is not authorization, so the exceptions are recorded and need explicit human acceptance.
- **Detection:** a person: the owner, reviewing the KAN-83 item 6 summary on 2026-11-24.
- **Root cause (DRAFT):** F-0046's residual is still open in three places: the public Playbook can't
  call the private agent-pr workflow, Genesis's caller PR #9 isn't merged, and
  private-agent-ddi-harness has no caller. When the agent met an uncovered repository, it fell back
  to the owner's identity.
- **Correction (DRAFT):** The three PRs stay open, unmerged, until the owner accepts or rejects each
  exception. If rejected, they are closed and reopened through the App once the repository has a
  caller.
- **Preventive action (DRAFT):** The agent stops at an uncovered repository and asks, instead of
  falling back. Callers for Genesis (merge #9) and private-agent-ddi-harness; for the public
  Playbook, an owner decision on how agent PRs reach it.
- **Verification (DRAFT):** Every agent PR in the 14 factory repositories is authored by
  ddi-factory[bot], or carries a recorded owner acceptance.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#124](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/124)
  (the finding); Drecoder/Engineering_Excellence_Playbook#120, #121; Drecoder/Genesis#18;
  Drecoder/private-agent-ddi-harness#1; KAN-83 comment 10221. Tickets KAN-83, KAN-69.
- **Status:** open.

## 2026-11-25: DDI harness pull request CI omits changed-module mutation evaluation by the Policy Engine

- **Rule:** EEP Test Quality §3 requires changed-module mutation measurement and Policy Engine
  evaluation on PRs, with whole-repository measurement on its own schedule.
- **Problem:** Ordinary DDI harness PR CI runs tests, demos, and negative fixtures. Its full
  mutation job runs on schedule, manual dispatch, or a labeled PR. The whole-repo summary reports
  mutation counts without evaluating changed modules against their merge-base baseline through the
  Policy Engine.
- **Detection:** Inspection of the harness PR workflow and the shared gates.
- **Root cause:** The harness workflow does not connect its Python measurements to the shared Policy
  Engine. The current central gate normalizer and mutation jobs are TypeScript-specific.
- **Correction:** Supply pinned, validated Python candidate and merge-base measurements to the
  existing Policy Engine. Use the same shared gate from each authorized harness consumer and leave
  all existing thresholds intact.
- **Preventive action:** Require the shared changed-module verdict on ordinary PRs. Keep the full
  mutation run and existing harness gates.
- **Verification:** Independent CI must demonstrate a passing changed-module verdict and rejection
  of missing evidence and regressed mutation for the exact PR candidate and merge base. Confirm the
  harness required checks enforce the resulting verdict.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#125](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/125)
  (the finding); [Public harness CI
  workflow](https://github.com/Drecoder/agent-ddi-harness/blob/main/.github/workflows/ci.yml) and
  [EEP Test Quality
  §3](https://github.com/Drecoder/Engineering_Excellence_Playbook/blob/main/00_UniversalStandards/14_Test_Quality.md).
- **Status:** open.

## 2026-11-26: Copies of the shared agent skills drifted from their canonical source

- **Rule:** Say each thing once, in the right place; drift is corrected where it is found (KAN-123).
- **Problem:** The seven shared agent skills had more than one copy. The account-level Factory
  Handoff skill lacked four changes merged in the private specs repository (the PR Hygiene step, the
  Communication Efficiency rule, the usage section, Skill Application in the starter prompt). Owner
  Summary existed only at account level and was missing from Skill Application's table. The specs
  README listed three of six skills.
- **Detection:** a person: the agent (Claude), comparing every copy during the KAN-123 skill
  assessment the owner requested on 2026-11-25 (US Central). No control compares skill copies.
- **Root cause (DRAFT):** Skills were copied into each place an agent loads them from, with no
  single canonical copy and no pin, so an update to one copy did not reach the others.
- **Correction (DRAFT):** The playbook becomes the one canonical home of all seven skills
  (Engineering_Excellence_Playbook#128). software-factory-specs keeps only private bindings pinned
  by commit SHA and drops its copies (software-factory-specs#27). The account-level copies become
  pointers to the pinned copies.
- **Preventive action (DRAFT):** Consumers read the skills only at the pinned commit (Skill
  Application step 3: never from an unpinned, local or synced copy) and repin through a reviewed PR.
  No new check is added; account-level copies remain outside any control.
- **Verification:** 2026-11-26 (CT), read on main: Engineering_Excellence_Playbook#128 merged with a
  merge commit (7c3cdca), so the pin 24ad373 is reachable; the seven skills under
  06_AgentZone/skills/ are unchanged since the pin. software-factory-specs#27 merged (06046b6) after
  its Gates verdict passed on head c38235d (run 45888498172, attempt 2); skills/ on main now holds
  only BINDINGS.md. The claude.ai owner-summary and factory-handoff skills are pointers to the
  pinned copies, read back in a session on 2026-11-26. The account copies are outside any control,
  so this last step is a person's check, not CI evidence.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#129](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/129)
  (the finding); Engineering_Excellence_Playbook#128; KAN-123 comment 10270.
- **Status:** open.

## 2026-11-30: The metric index names a CI queue-age metric that nothing writes, and omits the one the runner scaler writes and an alert reads

- **Rule:** New metrics are added to `metrics/promql/MASTER_INDEX.md` (AGENTS.md → Observability
  Rules; 02_BackendZone/04_Telemetry_Standards.md).
- **Problem:** `metrics/promql/MASTER_INDEX.md` §5 (CI Health), row "Stuck Apply Jobs", queries
  `ci_job_queue_age_seconds{workflow="apply"}`. No component writes that metric. The runner scaler
  (sovereign-vpc-gcp `scripts/ci/runner_scaler.py`, KAN-67) writes
  `custom.googleapis.com/ci_queued_job_age_seconds` labelled `pool`, and `modules/observability`
  alerts on it; it is not in the index. The index row and the running metric disagree in name and
  label.
- **Detection:** A person: found while checking the metric-index rule for KAN-127, which adds
  `ci_runner_outstanding_jobs`. No check reads the index, so nothing flagged it.
- **Root cause (DRAFT):** The rule has no check: nothing compares the metrics written or alerted on
  with the index, so the row written ahead of the build was never reconciled with what was built.
- **Correction (DRAFT):** One Playbook change to §5: replace the "Stuck Apply Jobs" row with the
  metric that runs (`ci_queued_job_age_seconds` by `pool`), and add `ci_runner_outstanding_jobs`
  (KAN-127).
- **Preventive action (DRAFT):** None proposed beyond the correction; a new check would be a new
  mechanism. Reconsider if the defect recurs.
- **Verification (DRAFT):** The index rows name only metrics that a component writes, checked
  against the sovereign-vpc-gcp metric descriptors in `modules/observability/main.tf`.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#143](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/143)
  (the finding); - metrics/promql/MASTER_INDEX.md §5 at EEP main 816c892
  - sovereign-vpc-gcp modules/observability/main.tf
    (`google_monitoring_metric_descriptor.queued_job_age`) at 8574727
  - sovereign-vpc-gcp scripts/ci/runner_scaler.py (`AGE_METRIC`) at 8574727
- **Status:** open.

## 2026-11-30: Three sovereign-vpc-gcp jobs, two of them on the runner pools, have no timeout-minutes

- **Rule:** Every job is bounded by `timeout-minutes` (AGENTS.md → CI Rules;
  00_UniversalStandards/15_Central_CI.md).
- **Problem:** In sovereign-vpc-gcp, `plan.yml` job `plan` ("Plan (dev)", runs on the
  `sovereign-plan` pool when `PLAN_RUNS_ON` is set), `apply.yml` job `apply` (the `sovereign-apply`
  pool), and `apply.yml` job `report` set no `timeout-minutes`, so GitHub's 360-minute default
  applies. The pooled jobs can hold a VM for six hours, and a run that chains the single gates job
  (245) and `Plan (dev)` can take about ten hours.
- **Detection:** A person: found while sizing the KAN-127 outstanding-work alert window against the
  configured job limits.
- **Root cause (DRAFT):** The rule is checked only by review; the central gates do not lint caller
  workflows for a missing `timeout-minutes`.
- **Correction (DRAFT):** Add `timeout-minutes` to the three jobs, sized from measured run times
  (`Plan (dev)` median 2.1, max 4.3 minutes; design record §4). A protected workflow change,
  owner-reviewed.
- **Preventive action (DRAFT):** None proposed beyond the correction; the factory-gate lint is a
  separate decision.
- **Verification (DRAFT):** Each of the three jobs declares `timeout-minutes`; a plan run on the
  pool passes.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#144](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/144)
  (the finding); - sovereign-vpc-gcp .github/workflows/plan.yml job `plan`,
  .github/workflows/apply.yml jobs `apply` and `report`, at 8574727
  - sovereign-vpc-gcp docs/design/2026-11-16-elastic-plan-pool.md §4 (measured run times)
- **Status:** open.

## 2026-11-30: A time-limited CI exception expired without warning, and the gate then blocked every pull request in the affected repository

- **Rule:** Exceptions live in a reviewed policy file with an owner and an expiry (AGENTS.md →
  Security Rules). The platform instruments itself: a failure found by a person looking is a finding
  in itself (AGENTS.md → Observability Rules).
- **Problem:** A reviewed, time-limited exception in a private infrastructure repository expired on
  2026-11-25. The gate failed closed, as designed, and every pull request in that repository failed
  its gates until the exception was renewed through a reviewed change on 2026-12-01. Nothing warned
  before the expiry, and the blocked pull requests went unnoticed for days. Resource-level details
  are restricted and kept in a private evidence record.
- **Detection:** A person, on 2026-11-30, by reading a red check. No signal warned before the expiry
  or reported the blocked pull requests.
- **Root cause (DRAFT):** Nothing reports an exception approaching expiry, and the remediation that
  would remove the need for the exception was not done by the expiry date. The gate's fail-closed
  behaviour is correct.
- **Correction (DRAFT):** The owner renewed the exception through a reviewed change, pending the
  underlying remediation (tracked privately).
- **Preventive action (DRAFT):** None proposed beyond the correction; a warning before expiry would
  be a new mechanism. Reconsider if an exception expires unnoticed again.
- **Verification (DRAFT):** Pull requests in the affected repository pass their gates again; closure
  waits for the underlying remediation, verified privately.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#145](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/145)
  (the finding); Restricted. The full record is preserved in a private evidence record in the
  affected repository:
  <https://github.com/Drecoder/sovereign-vpc-gcp/issues/15#issuecomment-7305083507>
- **Status:** open.

## 2026-12-02: The central gates label CKV_GCP_26 (VPC flow logs) as SEC-001/007 encryption, and no SEC-* policy names flow logs

- **Rule:** `SEC-*` policies are checkov check IDs run hard-fail by the central gates; each check
  maps to the written policy it enforces (07_Security_In_Depth.md §10; AGENTS.md Security Rules
  "Enforced as code").
- **Problem:** `gates.yml` hard-fails `CKV_GCP_26`, which checkov names "Ensure that VPC Flow Logs
  is enabled for every subnet in a VPC Network". The comment above `SEC_CHECKS` files it under
  "SEC-001/007 encryption and versioning". No `SEC-*` policy in 07_Security_In_Depth.md names
  network flow logs, so a blocking control enforces a rule that is not written, under the wrong
  policy ID. The AWS equivalent (CKV2_AWS_11) is not in the list at all, so GCP and AWS differ.
- **Detection:** A person: found while assessing the advisory CKV2_AWS_11 finding on Genesis #19
  (KAN-74).
- **Root cause (DRAFT):** The check-to-policy mapping is a hand-written comment, checked only by
  review; nothing verifies a check ID against the policy it is filed under.
- **Correction (DRAFT):** Owner decision: either write a SEC policy for network flow logs (or extend
  SEC-009 detection and audit) and relabel CKV_GCP_26 under it, or remove CKV_GCP_26 from the
  hard-fail list. A protected gates and playbook change, owner-reviewed. AWS parity (CKV2_AWS_11)
  follows the same decision.
- **Preventive action (DRAFT):** None proposed beyond the correction; a generated check-to-policy
  map is a separate decision.
- **Verification (DRAFT):** Every check ID in `SEC_CHECKS` is filed under a written SEC policy whose
  text matches the checkov check name.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#150](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/150)
  (the finding); - sovereign-vpc-gcp .github/workflows/gates.yml lines 168-172 at 8574727
  - checkov 3.2.469 `CKV_GCP_26` name: "Ensure that VPC Flow Logs is enabled for every subnet in a
    VPC Network"
  - 07_Security_In_Depth.md §10 SEC-001..SEC-014 (no flow-log policy)
  - Genesis #19 (KAN-74), where AWS flow logs to S3 were added under option A
- **Status:** open.

## 2026-11-24: The scheduled cleanup that the IaC standard requires for ephemeral units does not exist

- **Rule:** Every Deployment Unit declares a class: `persistent` or `ephemeral`. Ephemeral units
  carry a TTL label, are destroyed only through the apply pipeline, and are swept by a scheduled
  cleanup (AGENTS.md IaC Rules; 03_InfrastructureZone/01_IaC_Standards.md).
- **Problem:** No scheduled cleanup exists for ephemeral units in Genesis or sovereign-vpc-gcp. A
  control the standard requires silently does not run, so an expired or orphaned ephemeral unit (NAT
  gateway, Network Firewall endpoint, interface endpoints, public IPv4) would keep billing
  undetected.
- **Detection:** A person: found during the 2026-11-24 G1 ephemeral-lifecycle assessment. It was
  drafted as a finding on KAN-74 (comment, 2026-11-24) and never filed. Filed now, carried over to
  KAN-148 when KAN-74 was narrowed on 2026-12-02.
- **Root cause:** Unknown. The rule was written before any ephemeral unit existed, and no ticket
  implemented the sweep until KAN-74/KAN-148.
- **Correction (DRAFT):** KAN-148's ephemeral-lifecycle acceptance criteria: its own `ephemeral`
  unit with a `ttl` label, teardown only through the apply pipeline, and a scheduled detection job
  that alerts and deletes nothing.
- **Preventive action (DRAFT):** An independent inventory check under CI's identity, with a
  designed-to-fail case that catches a resource left behind (KAN-148).
- **Verification (DRAFT):** The detection job runs on schedule and alerts on a deliberately expired
  test resource. The post-teardown inventory run is linked on KAN-148.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#151](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/151)
  (the finding); - KAN-74 comment 10215 (2026-11-24): the drafted finding (severity high, due
  2026-12-24)
  - Genesis main `667eb1b` and sovereign-vpc-gcp `d4a57a5`: no sweep
  - KAN-148: the carried-over criteria
- **Status:** open.

## 2026-12-02: Genesis carries acceptance tests for three GCP applications that no ticket or roadmap item defines

- **Rule:** All work is a board ticket, and the ticket exists before the work starts; every change
  cites its ticket (AGENTS.md Work Tracking Rules).
- **Problem:** `tests/terratest/apps/gcp_apps_test.go` (`TestGCPAppsTDDMatrix`) requires non-empty
  plans for `apps/gcp/data-refiner`, `apps/gcp/vuln-detector` and `apps/gcp/scan-engine`, whose
  `main.tf` and `app.yaml` are empty. No Jira ticket, Sprint criterion or roadmap item defines these
  applications. The three rows fail on every run and are part of the cycle that blocks Genesis #7
  (KAN-71), so unowned work blocks G1-scope delivery.
- **Detection:** A person: found while reconciling the remaining Genesis acceptance failures against
  the roadmap on 2026-12-02.
- **Root cause:** Unknown. The scaffold and its tests reached main without a ticket. Nothing checks
  that an acceptance test maps to a ticket.
- **Correction (DRAFT):** Owner decision: assign the three applications to a roadmap ticket with
  requirements, or retire them as out of scope through a reviewed change that names this finding.
  Until then the tests stay, run and are reported.
- **Preventive action:** None proposed beyond the correction.
- **Verification (DRAFT):** Each of the three test rows maps to a ticket in Jira, or their removal
  is merged by an owner-reviewed change citing this finding.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#152](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/152)
  (the finding); - Genesis main: `tests/terratest/apps/gcp_apps_test.go`, `apps/gcp/*/main.tf` (0
  bytes)
  - Genesis #7 run 46936483203 and #19 run 46945581725: the three rows fail with "resulted in an
    empty plan"
  - specs `roadmap/software-factory-roadmap.md` and `sprints/2026-12/planning.md` on main: no GCP
    application requirement
  - KAN-71 (scope narrowed 2026-12-02)
- **Status:** open.

## 2026-12-02: Mutation testing of a factory-orchestrator pull request cannot finish inside the CRAP job: every mutant reruns 21 isolated test processes

- **Rule:** Mutation score is tracked for every changed module and evaluated by the Policy Engine;
  every job is bounded by `timeout-minutes`; compute is spent in proportion to the work (AGENTS.md
  Test Quality, CI and Agent Rules).
- **Problem:** On factory-orchestrator #14 (head 65a2157), the CRAP (Policy Engine) job hit its
  90-minute timeout and was cancelled, so the Gates verdict failed with no mutation evidence. The
  gate mutates the changed files twice: once on the head (485 mutants, 49 min 20 s) and once on the
  merge base (480 mutants, cancelled after 39 min). The separate Mutation job would then run the
  head a third time. With `testRunner: command` and `coverageAnalysis: off`, every mutant runs the
  whole `npm test`. Its `node --test` starts a separate process for each of the 21 test files, and
  each one pays for Node startup, TypeScript stripping and imports (about 12 s per mutant per
  process in CI). The 195 tests themselves take under 0.5 s. The control failed closed: nothing
  passed falsely, but G1 item KAN-14 cannot produce mutation evidence for any change to
  `src/orchestrator.ts` (359 mutants).
- **Detection:** A control: the job timeout cancelled the CRAP job (run 46365950291). Diagnosed by
  the agent on 2026-12-02 from the job log and local measurement.
- **Root cause:** Verified locally (Node 22.23.5, Stryker 10.1.1, `src/dynamo-lease-table.ts`, 123
  mutants, concurrency 2): `npm test` takes 6.1 s, of which test execution is 0.49 s. With
  `--experimental-test-isolation=none` the same 195 tests pass in 0.66 s with coverage. Mutation
  takes 8 min 53 s with `npm test` and 55 s in-process, with identical results (122 killed in both,
  0 differences). Contributing: the gate runs mutation up to three times per pull request, and
  `src/orchestrator.ts` concentrates 359 mutants and several responsibilities.
- **Correction:** DRAFT, owner decision: run the orchestrator's tests in one process (a repository
  change that keeps every test and the mutation threshold), after checking that line coverage is
  measured the same way (1868 of 1870 lines in-process vs 1870 isolated, to be explained before
  adoption). Optionally split `src/orchestrator.ts` along its responsibilities (lease fence, budget,
  dispatch, CI results).
- **Preventive action:** DRAFT: evaluate per-test coverage analysis (a Stryker runner that supports
  it) and remove the duplicate head mutation run in the shared gate, each as its own owner-reviewed
  gate change with self-tests.
- **Verification (DRAFT):** The CRAP and Mutation jobs on a pull request that changes
  `src/orchestrator.ts` complete within their existing timeouts, with a mutation score at or above
  the 0.74 floor and the same killed set as the isolated run.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#155](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/155)
  (the finding); -
  <https://github.com/Drecoder/factory-orchestrator/actions/runs/46365950291/job/141671630824> (Done
  in 49 minutes and 20 seconds for 485 mutants; base run cancelled at the 90-minute timeout)
  - factory-orchestrator 65a2157: `package.json` test script; `src/orchestrator.ts` (517 lines)
  - sovereign-vpc-gcp d1857be `gates.yml`: CRAP job `timeout-minutes: 90`; Stryker config
    `testRunner: command`, `coverageAnalysis: off`
  - Local measurement, 2026-12-02 (agent claim, not CI evidence): the timings and identical killed
    sets above
- **Status:** open.

## 2026-12-02: The pinned AWS Lambda Node.js 22 base image ships cross-spawn 7.0.6 (CVE-2026-137199, critical), and the current upstream image still does

- **Rule:** Scanners block on CRITICAL or CISA KEV; an image finding is fixed at its source, never
  excepted; base images are pinned by digest and repinned through reviewed pull requests (AGENTS.md
  Supply Chain, Container and Security Rules).
- **Problem:** The factory-orchestrator image scan blocks on `cross-spawn@7.0.6`, CVE-2026-137199
  (CRITICAL). The package is not in the repository's lockfile; it ships inside the base image. It
  appeared on the pinned image (`public.ecr.aws/lambda/nodejs:22@sha256:d4d50c79…`) in
  factory-orchestrator #16, and remains in the current upstream image (`@sha256:b0fa88af…`, resolved
  by the owner 2026-12-02) in #17. Every orchestrator pull request is blocked from merging, so G1
  item KAN-14 cannot deliver. Nothing is deployed: the orchestrator has no production runtime yet.
- **Detection:** A control: the central gates' image scan (Trivy, CRITICAL or KEV blocks),
  factory-orchestrator #16 and #17.
- **Root cause:** DRAFT: a newly published CVE in a package bundled with the AWS base image, most
  likely npm's own dependency (location in the image not yet confirmed). No patched upstream image
  yet. Contributing: the repository has no Dependabot configuration for its Docker base image, so
  new upstream builds are not proposed automatically.
- **Correction:** DRAFT, owner decision: (a) wait for AWS to publish a patched `lambda/nodejs:22`
  build and repin through #17; or (b) if the package belongs to npm, which the runtime stage does
  not need, remove it from the runtime stage at source (an image-minimisation change,
  owner-reviewed), keeping npm in the build and test stages. No exception in either case.
- **Preventive action:** DRAFT: a Dependabot `docker` entry for the Dockerfile, so upstream
  base-image rebuilds open pull requests that run every gate.
- **Verification (DRAFT):** The image scan of a factory-orchestrator pull request reports no
  CRITICAL or KEV finding on its exact head, and main is repinned through a merged, gated pull
  request.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#157](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/157)
  (the finding); -
  <https://github.com/Drecoder/factory-orchestrator/actions/runs/47005536071/job/143909546546> (#16,
  pinned digest d4d50c79…: 1 blocking, cross-spawn@7.0.6)
  - <https://github.com/Drecoder/factory-orchestrator/actions/runs/47006911087/job/143914390216> (#17,
    current digest b0fa88af…: 1 blocking, cross-spawn@7.0.6)
  - factory-orchestrator `Dockerfile` (base stage) and `package-lock.json` (no cross-spawn)
- **Status:** open.

## 2026-12-02: The mutation and CRAP gates skip a pull request that changes only tests, so a test change is never measured for the detection it adds or removes

- **Rule:** "No existing function's CRAP, and no module's mutation score … gets worse than its
  baseline" (AGENTS.md Test Quality Rules, Ratchet the past). A passing suite counts only if its
  tests could fail.
- **Problem:** factory-orchestrator #19 changes only `test/contract/fence.test.ts`. It adds four
  tests that kill seven surviving mutants in `src/orchestrator.ts`. Neither gate measured that
  change:
  - The Mutation job printed "No changed file inside mutation.paths; nothing to mutate on this pull
    request."
  - The CRAP job printed "No changed TypeScript/JavaScript source; nothing for the CRAP gate to
    decide."
  The ratchet works in one direction only. A pull request that deletes or weakens tests, the fence
  tests included, lowers a module's mutation score and coverage with no gate measuring it. The
  caller runs on `pull_request` only, so no later run on `main` catches it either. The only
  remaining control is the code-owner review of the diff.
- **Detection:** A person, not a control. While collecting evidence for #19, the agent read the job
  logs to report the remaining survivors and found that no mutation measurement had run. No alert or
  signal reports the skip as missing evidence.
- **Root cause:** In sovereign-vpc-gcp `gates.yml` at 6d595f1, the two gates select files
  differently:
  - The Mutation job builds its file list from changed files inside `mutation.paths` (lines
    1144–1155). Those paths list source files only.
  - The CRAP job's `src_filter` (line 661) drops test files, then exits when no source file changed
    (lines 662–665).
  Both gates key on changed source files, but the measurement depends on the source *and* its tests.
  Tests changing is a change to what the measurement depends on.
- **Correction (DRAFT):** DRAFT, owner decision (shared-gate change, not made): when a pull request
  changes test files, run mutation for the `mutation.paths` modules those tests exercise (or all of
  them, if the mapping is not known), on head and merge base, and apply the same ratchet.
- **Preventive action (DRAFT):** DRAFT:
  - A gate self-test fixture in `tests/gates/` with a test-only change that deletes a killing test.
    It is designed to fail: the gate must report the mutation score dropping.
  - A skip that leaves the ratchet unchecked is reported as missing evidence in the Gates verdict,
    never as "nothing to decide".
- **Verification:** On a fixture pull request that removes a test killing a mutant, the Gates
  verdict fails with the module's mutation score below its baseline. On one that adds a killing
  test, the score is reported and rises.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#158](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/158)
  (the finding); - factory-orchestrator #19 at 8eaa0c0: Mutation job
  <https://github.com/Drecoder/factory-orchestrator/actions/runs/47012102539/job/143932526741> and
  CRAP job
  <https://github.com/Drecoder/factory-orchestrator/actions/runs/47012102539/job/143932372278> (both
  skipped with the messages above).
  - sovereign-vpc-gcp 6d595f1 `.github/workflows/gates.yml` lines 661–665 and 1144–1155.
  - factory-orchestrator `.github/workflows/gates.yml`: triggers on `pull_request` only.
  - The seven mutants on #19 were shown killed by hand-applying each one locally. This is an agent
    claim, not CI evidence.
- **Status:** open.

## 2026-12-03: QP-021 blocks a change that removes an already-killed mutant, because it ratchets the mutation score ratio rather than detection

- **Rule:** "No existing function's CRAP, and no module's mutation score … gets worse than its
  baseline" (AGENTS.md Test Quality Rules). The Policy Engine applies it as QP-021: a module's
  mutation score does not fall below its baseline. It also says "Counts, never ratios"
  (17_Quality_Policy_Engine.md).
- **Problem:** factory-orchestrator #20 (head 7336fa0) replaces the literal `jiraWriteTimeoutMs: 10 * 1000` in `src/orchestrator.ts` with a shared constant, `JIRA_WRITE_TIMEOUT_MS`, imported from
  `src/ports.ts`. The literal produced one ArithmeticOperator mutant (`10 / 1000`), which the tests
  killed. The identifier produces none.
  - Base: 328 of 359 detected (0.9136).
  - Head: 327 of 358 detected (0.9134).
  - The surviving set is identical: no mutant newly survives and none was lost to a weaker test.
  QP-021 compares the two ratios and blocks, so the CRAP gate and the Gates verdict fail on a change
  that leaves detection exactly as it was.
  Any change that removes killed mutants (deleting dead code, replacing a literal with a named
  constant, simplifying an expression) can fail the ratchet the same way. That turns the rule
  against the refactorings the playbook asks for (module cohesion, DRY). It fails closed: nothing
  passes falsely. But it blocks correct work, on the G1 critical path.
- **Detection:** A person, not a control. The CRAP gate reported "QP-021 src/orchestrator.ts:
  mutation score fell below the baseline (value 0.9134)". The agent ran Stryker 10.1.1 locally on
  `src/orchestrator.ts` at base 57b4901 and head 7336fa0, with the same tests in single-process
  mode, and compared every mutant by mutator, line and status.
- **Root cause:** QP-021 ratchets a ratio. A ratio falls when a killed mutant disappears, even
  though no detection is lost. The rule's intent, that no change weakens what the tests detect, is a
  property of the survivors and not of the ratio.
- **Correction (DRAFT):** DRAFT, owner decision (a policy change: a new rule-set version, never an
  edit). Ratchet detection instead of the ratio. For example, block when the head has a surviving
  mutant whose fingerprint (mutator, replacement, normalized source) was killed at the base, or when
  survivors on unchanged code increase. Keep the floor (QP-020-style) as a ratio.
- **Preventive action (DRAFT):** DRAFT: a conformance vector in
  `schemas/examples/policy_engine/vectors.json` in which a killed mutant is removed and the
  survivors are unchanged. It is designed to PASS, and a paired vector in which one new survivor
  appears is designed to BLOCK.
- **Verification:** Both vectors pass in the reference engine and in the policy-engine service.
  factory-orchestrator #20, or its successor, passes the CRAP gate with no change to tests or
  thresholds.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#159](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/159)
  (the finding); - CRAP job:
  <https://github.com/Drecoder/factory-orchestrator/actions/runs/47013636699/job/143937612376>
  (Decision: BLOCK, QP-021, value 0.9134).
  - Gates verdict:
    <https://github.com/Drecoder/factory-orchestrator/actions/runs/47013636699/job/143941923389>.
  - The local per-mutant comparison: the only difference is `('ArithmeticOperator',
    'jiraWriteTimeoutMs: 10 * 1000,', '10 / 1000', 'Killed')`, present at the base and absent at the
    head. This is an agent claim, not CI evidence.
  - `00_UniversalStandards/17_Quality_Policy_Engine.md` line 124 (QP-021) and line 62 ("Counts,
    never ratios").
- **Status:** open.

## 2026-12-07: An owner's update-branch merge commit on an agent pull request turned the agent-pr authorship check red

- **Rule:** Agents act on GitHub as their own identities, and the shared `agent-pr` workflow refuses
  unless every commit on the branch is agent-authored (AGENTS.md Agent Rules and Security Rules;
  F-0096, fixed under KAN-69). A required or visible control should fail only on the defect it
  guards against (AGENTS.md CI Rules, "each check is shown to fail on the defect it guards
  against").
- **Problem:** On factory-orchestrator #22 (`agent/kan-14-repin-gates-83-merge`), the owner updated
  the branch from `main` through GitHub. That created merge commit `77a9aa4` (two parents; author
  Andres Arias; committer GitHub; message "Merge branch 'main' into
  agent/kan-14-repin-gates-83-merge"). The push re-ran `agent-pr-caller`, and `agent-pr.yml` step 4
  refused before step 5's "already open" check: "commits not authored by an agent identity (F-0096):
  77a9aa4 authored by Andres Arias". Every gate on that head passed; only the `open / open` check is
  red, and the PR shows "unstable". A routine owner action produces a red check that carries no
  defect, which teaches people to ignore that check.
- **Detection:** A control: the 2026-12-07 KAN-94 reconciliation run read the failing job's log
  after the Dec 7 handoff reported #22 as green.
- **Root cause (DRAFT):** `agent-pr.yml` checks the author of every commit in the base...head
  comparison, with no case for a merge commit whose content comes only from agent commits and the
  reviewed base. The guard was designed for commits an agent or a person writes, not for the GitHub
  update-branch merge.
- **Correction (DRAFT):** DRAFT, owner decision. Keep the guard's refusal for any non-agent content.
  Exempt a merge commit only when (a) its second parent is reachable from the base branch and (b)
  its tree equals the conflict-free merge of its parents (`git merge-tree --write-tree`), so the
  exemption admits no new content. Two weaker options are rejected because they weaken the guard:
  skipping the check once a PR is open (any later non-agent push would pass) and exempting every
  merge committed by GitHub (web conflict resolution also commits as GitHub, with arbitrary
  content). Alternatively, change no code: update agent branches only by agent re-push or a
  rebase-style update that keeps agent authors. Keep `77a9aa4` in history as the owner's commit; no
  rewrite or force-push.
- **Preventive action (DRAFT):** DRAFT: designed-to-fail fixtures for the guard: an owner-authored
  non-merge commit fails; a merge with conflict-resolution edits fails; a merge whose second parent
  is not on the base fails; a clean update-branch merge passes.
- **Verification (DRAFT):** DRAFT: the four fixtures run in the central gates' self-test and each is
  shown to fail before the fix where it should; a clean GitHub update-branch merge on an agent PR
  leaves `open` green; an owner-authored non-merge commit still turns it red.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#175](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/175)
  (the finding); - Failing job:
  <https://github.com/Drecoder/factory-orchestrator/actions/runs/47772718551/job/146472670697>
  ("commits not authored by an agent identity (F-0096): 77a9aa4 authored by Andres Arias").
  - Commit: <https://github.com/Drecoder/factory-orchestrator/commit/77a9aa417e> (2 parents,
    committer GitHub).
  - Guard: sovereign-vpc-gcp `.github/workflows/agent-pr.yml`, step 4 (lines 105-111) runs before
    step 5's open-PR check (lines 113-117), at main.
  - Record:
    <https://github.com/Drecoder/software-factory-specs/blob/main/daily-scrum/software-factory/claude/2026-12-07/01-engineering-intelligence.md>
    (candidate A). Related: F-0096, F-0124.
- **Status:** open.

## 2026-12-07: The Go gates job uses about 9 GB of disk against a declared need of 5 that no measurement set, and failed twice on Genesis #23

- **Rule:** "Every job starts with a disk preflight and ends with its low point ... Needs come from
  measured low points, never from guesses" and "Find the inefficiency before buying capacity"
  (AGENTS.md CI Rules).
- **Problem:** Genesis's gates caller passes no `disk-need-gb`, so the Go gates job uses the central
  default of 5 GB. On Genesis #25 (Go gates passed, run 47769208099, job 146461449804) the preflight
  found 13 GB free, needed 5, deleted nothing, and the job's low point was 4 GB free at 07:12:17Z,
  inside "Licenses (denied blocks)" (07:10:30-07:12:32): about 9 GB used against a declared 5. On
  Genesis #23 both attempts of run 47764988207 (jobs 146448044068 and 146452702257) stopped inside
  the same step without a conclusion, and their logs are gone (BlobNotFound), consistent with the
  runner running out of disk. #23 and `main` list the same 110 modules in `go.sum`; #23 changes
  versions only.
- **Detection:** A control: the gates' own disk-low-point report on Genesis #25, read during the
  2026-12-07 KAN-94 reconciliation, with the Go gates check failing on Genesis #23.
- **Root cause (DRAFT):** DRAFT (hypothesis): the declared need was never set from a Go measurement,
  and the Go license step (`GATE_LICENSE_GO`, syft over the whole `GOMODCACHE`) is where the low
  point falls; a small margin plus run-to-run variance then fails the job. Not yet independently
  established.
- **Correction (DRAFT):** DRAFT, owner decision: measure the license step alone in the pinned gates
  environment (free disk before and after, `GOMODCACHE` size, syft temp and SBOM size), then choose
  between shrinking the step (scan only the modules the build uses, or clean its scratch output) and
  a measured `disk-need-gb`. No capacity change before that measurement (owner decision 12,
  2026-12-07: Codex measures it under KAN-71).
- **Preventive action (DRAFT):** DRAFT: every stack's declared disk need cites the measured low
  point it came from, and the low-point warning under 5 GB is treated as a finding, not a log line.
- **Verification (DRAFT):** DRAFT: Genesis's Go gates pass on #23's head (or its successor) with a
  low point at or above the warning threshold, from a run whose need was set from the measurement.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#176](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/176)
  (the finding); - Genesis #25 Go gates:
  <https://github.com/Drecoder/Genesis/actions/runs/47769208099/job/146461449804>:
  `{"event":"free_disk","job":"go","need_gb":5,"before_gb":13,...}` and
  `{"event":"disk_low_point","job":"go","min_free_gb":4,"at":"07:12:17"}`.
  - Genesis #23: <https://github.com/Drecoder/Genesis/pull/23> , run 47764988207 attempts 1 and 2
    (jobs 146448044068, 146452702257), both stopped in "Licenses (denied blocks)".
  - Gates default `disk-need-gb: 5` and `GATE_LICENSE_GO` at sovereign-vpc-gcp
    `d1857bef8b029281b4e5d5dc91792a5eb8deaafa` (Genesis's pin).
  - An independent host-run reproduction was blocked: the session egress refused proxy.golang.org
    (403).
  - Record:
    <https://github.com/Drecoder/software-factory-specs/blob/main/daily-scrum/software-factory/claude/2026-12-07/01-engineering-intelligence.md>
    (candidate B). Related: F-0007.
- **Status:** open.

## 2026-12-07: No factory store has a restore procedure or a restore test, and the orchestrator's design record cites a recovery runbook that does not exist

- **Rule:** "Backups are encrypted and restore-tested" (07_Security_In_Depth.md); whether restores
  work "is shown by backup monitoring and restore tests" (16_Service_Design_Record.md §3).
- **Problem:** No restore has ever been exercised for any store: the GCS Terraform state (versioned,
  never restored), the compliance SQLite stores (no backup), the notepad FileStore (loss detected,
  not recoverable), and the orchestrator's DynamoDB tables (PITR designed, not provisioned).
  factory-orchestrator `design/service_design_record.v1.json` gives a region-loss procedure "restore
  tables from point-in-time backup by runbook", and no such runbook exists in any repository;
  sovereign `scripts/deploy.sh` and `scripts/destroy.sh` are empty.
- **Detection:** A person: the agent's read-only recovery assessment of 2026-12-07 (Project
  `claude/recovery-assessment-2026-12-07.md`), searching ten repositories for restore procedures and
  tests.
- **Root cause (DRAFT):** DRAFT: recovery objectives exist as a contract (`recovery_objectives.v1`),
  but nothing consumes them yet (16_Service_Design_Record.md) and no control requires a restore
  test.
- **Correction (DRAFT):** DRAFT (owner decision Q1, 2026-12-07: G1-adjacent): the EEP recovery
  standard extends 16_Service_Design_Record.md; run the non-destructive drills (B: restore a GCS
  state generation to a local file; D: orchestrator takeover tests) now; the DynamoDB PITR
  restore-to-new-table drill after KAN-36 and KAN-52; write the region runbook the design record
  cites.
- **Preventive action (DRAFT):** DRAFT: every store with a backup-requiring data class declares a
  restore test whose result is evidence (span, log, metric), at a stated interval.
- **Verification (DRAFT):** DRAFT: drill B's restored state shows the same resources as the live
  unit; the PITR drill restores to a new table with matching item counts; the cited runbook exists.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#184](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/184)
  (the finding); - Project `claude/recovery-assessment-2026-12-07.md` §0, §5, §7.
  - factory-orchestrator `design/service_design_record.v1.json`
    (`recovery_objectives.failover.procedure`) at `d2ae897`.
  - Owner decisions Q1 and Q2: Specs `handoffs/claude/handoff-2026-12-07-h.md`.
  - Related, not the same finding: F-0027 (the design record had no gate); this finding is about
    restores never being exercised.
- **Status:** open.

## 2026-12-07: The GCP project has no budget alert, so compute that fails to return to zero is caught by no control

- **Rule:** "Every project or account is vended with a budget and alerts at 50%, 90%, and 100% of
  its monthly amount (`AP-COST-003`)" (03_InfrastructureZone/05_Cost.md §3).
- **Problem:** sovereign-vpc-gcp's README lists budget alerts as "Not here yet", and
  `docs/observability.md` records them as a follow-up needing a billing-account grant. Runner pools
  scale to zero by the scaler (verified 2026-12-07), but nothing alerts on spend if a pool, a bake
  VM or a GPU bench VM is left running. AWS has an approved $25 budget design (KAN-52); GCP has
  none.
- **Detection:** A person: the agent's FinOps review during the 2026-12-07 recovery and
  scale-to-zero assessment.
- **Root cause (DRAFT):** DRAFT: the budget needs a billing-account permission the CI identities do
  not hold, so it was deferred.
- **Correction (DRAFT):** DRAFT, owner decision: a GCP budget with alerts on the project, created by
  the owner (billing-account scope), not by an agent identity.
- **Preventive action (DRAFT):** DRAFT: the scale-to-zero verification after each rollout or drill
  records spend against the budget.
- **Verification (DRAFT):** DRAFT: a budget exists with at least one alert threshold, read back from
  the billing API.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#185](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/185)
  (the finding); - sovereign-vpc-gcp `README.md` ("Not here yet: ... budget alerts") and
  `docs/observability.md` line 51, at `89998e8`.
  - KAN-52 comment 10298 (AWS budget approved; GCP not covered).
- **Status:** open.

## 2026-12-07: GitHub is the only authoritative copy of the factory's Shared Intelligence (journal, register, CAPA evidence, handoffs)

- **Rule:** "Replication is not a backup"; a store whose class requires backup declares one
  (16_Service_Design_Record.md §3, DR-009).
- **Problem:** The proof journal, CAPA register and evidence (EEP) and the handoffs and Daily Scrum
  records (Specs) exist only in GitHub; the claude.ai Project holds copies of some Claude handoffs
  only. No mirror, export or backup is recorded, and no data class is assigned to these stores.
- **Detection:** A person: the agent's recovery assessment of 2026-12-07; the Shared Intelligence
  cold-start drill (empty folder to working context in about 2 s) proved retrieval, not
  recoverability after loss of GitHub.
- **Root cause (DRAFT):** DRAFT: Shared Intelligence was designed around git history as the record,
  without a data class or recovery objective.
- **Correction (DRAFT):** DRAFT, owner decision (Q2 left the GitHub-loss RPO open): accept GitHub as
  the single copy for the MVP with a stated RPO, or add an off-GitHub copy under an existing
  mechanism.
- **Preventive action (DRAFT):** DRAFT: Shared Intelligence stores carry a data class and a recovery
  objective in the recovery standard.
- **Verification (DRAFT):** DRAFT: the decision is recorded; if a copy is chosen, a restore of the
  journal and register from it matches main's digests.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#186](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/186)
  (the finding); - Project `claude/recovery-assessment-2026-12-07.md` §2, §5, §6.
  - Cold-start drill: EEP and Specs cloned from an empty folder; register and journal digests
    matched main (2026-12-07).
- **Status:** open.

## 2026-12-07: Five sovereign-vpc-gcp units have no committed provider lock file, so each init resolves provider versions afresh

- **Rule:** "Pin every input: packages by exact version in a committed lockfile" (AGENTS.md Supply
  Chain Rules).
- **Problem:** `live/_bootstrap/gcp/identity`, `live/_bootstrap/gcp/state`, `live/dev/gcp/network`,
  `live/dev/gcp/observability` and `live/dev/gcp/runners` have no committed `.terraform.lock.hcl`
  and none is ignored; only the GPU bench unit and `modules/inference` commit one. The owner's
  KAN-125 rollout (2026-12-07) stopped at runbook step 1 on five untracked local lock files; the
  runners plan used hashicorp/google 8.12.0, matching the earlier local lock, but nothing enforces
  that.
- **Detection:** A person: the agent, reading the runbook step 1 stop on 2026-12-07 (KAN-125 comment
  10367).
- **Root cause (DRAFT):** DRAFT: lock files were created locally at each init and never committed
  for these units.
- **Correction (DRAFT):** DRAFT: commit each unit's lock file from a reviewed init in the pinned
  toolchain, in one structural change (no provider upgrade).
- **Preventive action (DRAFT):** DRAFT: the HCL gate fails a unit without a committed lock file,
  shown failing on a fixture.
- **Verification (DRAFT):** DRAFT: each unit's plan in CI uses its committed lock and shows no
  provider change.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#187](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/187)
  (the finding); - KAN-125 comment 10367 (step 1 stop; lock files moved to
  `~/src/tf-lock-backup-20261207`).
  - sovereign-vpc-gcp `main` `89998e8`: `git ls-tree` lists lock files only under
    `live/dev/gcp/inference-gpu-bench` and `modules/inference`.
- **Status:** open.

## 2026-12-08: A re-run job sat queued with the plan pool at zero, because job re-runs do not trigger the runner scaler

- **Rule:** "Compute runs only when called" requires a scale-from-zero path for every queued job;
  "the platform instruments itself": queued-job age needs its own alert (AGENTS.md CI and
  Observability Rules).
- **Problem:** On 2026-12-08 the failed jobs of sovereign-vpc-gcp #70 were re-run with the plan pool
  at 0. `runner-scaler` did not start: its `workflow_run` `requested` trigger fires only for new
  runs, not re-runs. The jobs waited until a person dispatched the scaler by hand.
- **Detection:** A person: the agent, during the KAN-125 runtime proof (handoff 2026-12-08-d,
  technical debt table).
- **Root cause (DRAFT):** DRAFT: the scale-from-zero trigger covers new workflow runs only; a re-run
  of an existing run emits no event the scaler listens to. Confirmed: the trigger definition.
  Hypothesis: no other path (the hourly sweep) is faster.
- **Correction (DRAFT):** DRAFT: none authorized yet (owner decision Q4, 2026-12-08: recording
  authorizes no remediation). Workaround kept for G1: dispatch `runner-scaler` by
  `workflow_dispatch` after any re-run.
- **Preventive action (DRAFT):** DRAFT: decided with KAN-119's drill; F-0034's acceptance criteria
  are unchanged.
- **Verification (DRAFT):** DRAFT: a re-run against an empty pool starts within the scaler's normal
  latency without a manual dispatch, shown failing first.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#193](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/193)
  (the finding); - **Measured:** about 11 minutes queued before the manual dispatch; scaler run
  <https://github.com/Drecoder/sovereign-vpc-gcp/actions/runs/48009507965> reported
  `{"current":0,"queued":2,"target":2}`.
  - **Projected, not measured:** up to 60 minutes per re-run, bounded by the hourly sweep.
  - Re-run: <https://github.com/Drecoder/sovereign-vpc-gcp/actions/runs/47999154978> (attempt 2).
  - Owner decision Q4 (2026-12-08): record as a recurrence of F-0034 through CAPA; severity and
    ticket are the owner's (medium proposed: the hourly sweep is a working bound).
  - **Same pattern as F-0034** (shared fingerprint and rule). It is not recorded as `recurs`: the
    register reserves `recurs` for a finding closed before this one was found
    (`findings_register.v2`, refs.recurs; tests/journal/register.py), and F-0034 was open on that
    date. F-0034's acceptance criteria are unchanged.
- **Status:** open.

## 2026-12-07: npm 10's bundled cross-spawn 7.0.6 (CVE-2026-137199, critical) blocks the aws-builder-agent and gcp-reviewer-agent images

- **Rule:** Scanners block on CRITICAL or CISA KEV; an image finding is fixed at its source, never
  excepted (AGENTS.md Container and Security Rules).
- **Problem:** The image scans on aws-builder-agent #47 and gcp-reviewer-agent #16 (the KAN-159
  repins) block on `cross-spawn@7.0.6 CVE-2026-137199 (CRITICAL)`. aws-builder-agent's fix is on the
  G1 critical path: KAN-72 step 1 changes that repository (owner decision Q6, 2026-12-08).
- **Detection:** A control: the central gates' image scan (CRITICAL or KEV blocks).
- **Root cause (DRAFT):** DRAFT: not the projects: neither `package-lock.json` contains cross-spawn.
  npm 10.9.9, bundled in `node:22-*-slim`, ships `npm/node_modules/cross-spawn` 7.0.6 (via
  `foreground-child`), and each `runtime` stage inherits `/usr/local/lib/node_modules/npm`. npm
  10.9.11 still bundles 7.0.6; npm 11.21.3 and 12.2.3 bundle none, so a new node:22 image alone will
  not fix it (host-run checks, provisional). Same root cause as F-0157 (factory-orchestrator).
- **Correction (DRAFT):** DRAFT, owner's choice, no exception: (a) remove npm and corepack from the
  `runtime` stage (the entrypoint is plain `node`); (b) a runtime base without npm (needs golden
  tasks); (c) wait for an npm 10 with cross-spawn 7.1.x (none exists).
- **Preventive action (DRAFT):** DRAFT: a Dependabot `docker` entry per repository (as F-0157's
  draft).
- **Verification (DRAFT):** DRAFT: each repository's image scan passes on its repin head with no
  exception.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#194](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/194)
  (the finding); -
  <https://github.com/Drecoder/aws-builder-agent/actions/runs/47882862203/job/146851968796>
  - <https://github.com/Drecoder/gcp-reviewer-agent/actions/runs/47883477678/job/146854168475>
  - Severity proposed high to match F-0157; the owner sets it.
  - **Same pattern as F-0157** (shared fingerprint and rule). It is not recorded as `recurs`: the
    register reserves `recurs` for a finding closed before this one was found
    (`findings_register.v2`, refs.recurs; tests/journal/register.py), and F-0157 was open on that
    date. F-0157's acceptance criteria are unchanged.
- **Status:** open.

## 2026-12-07: The Policy Engine and rig repositories have no protection on main

- **Rule:** Staging and prod merges need human approval, enforced by branch protection with no
  bypass; agents cannot change their evaluator (AGENTS.md Security and Agent Rules).
- **Problem:** `GET /repos/Drecoder/{policy-engine,rig}/rules/branches/main` returns no ruleset.
  policy-engine is the Quality Policy Engine (an evaluator); rig feeds the gates. Agent credentials
  have pushed branches to policy-engine (#5, #6), so "agents cannot change their evaluator" rests on
  behavior, not a control.
- **Detection:** A person: the agent's live-ruleset reassessment, EEP #181 (2026-12-07).
- **Root cause:** Shared with F-0038 (confirmed by F-0038's record): rulesets were added repository
  by repository; nothing lists which repositories lack one.
- **Correction (DRAFT):** DRAFT: the owner applies the existing factory ruleset template (no
  deletion, no force-push, pull request, required status checks) to each repository. Settings are
  the owner's.
- **Preventive action:** KAN-129's scheduled protection check, shared with F-0038 (owner decision
  Q8, 2026-12-08); no new preventive action.
- **Verification:** Each repository returns deletion, non_fast_forward, pull_request and
  required_status_checks on `main`.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#195](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/195)
  (the finding); - EEP #181 (merged 2026-12-07):
  <https://github.com/Drecoder/Engineering_Excellence_Playbook/pull/181>
  - Owner decision Q8 (2026-12-08): two findings recurring F-0038; severity high, evaluator group
    first within high.
  - Both components are added to the register's component list in the projection pull request.
  - **Same pattern as F-0038** (shared fingerprint and rule). It is not recorded as `recurs`: the
    register reserves `recurs` for a finding closed before this one was found
    (`findings_register.v2`, refs.recurs; tests/journal/register.py), and F-0038 was open on that
    date. F-0038's acceptance criteria are unchanged.
- **Status:** open.

## 2026-12-07: factory-sandbox and agent-ddi-harness have no protection on main

- **Rule:** Staging and prod merges need human approval, enforced by branch protection with no
  bypass; agents cannot change their evaluator (AGENTS.md Security and Agent Rules).
- **Problem:** `GET /repos/Drecoder/{factory-sandbox,agent-ddi-harness}/rules/branches/main` returns
  no ruleset. factory-sandbox is KAN-59's dry-run target (G1 DoD steps 5–11); agent-ddi-harness is
  public and a PTP dependency (owner input; no scope added).
- **Detection:** A person: the agent's live-ruleset reassessment, EEP #181 (2026-12-07).
- **Root cause:** Shared with F-0038 (confirmed by F-0038's record): rulesets were added repository
  by repository; nothing lists which repositories lack one.
- **Correction (DRAFT):** DRAFT: the owner applies the existing factory ruleset template (no
  deletion, no force-push, pull request, required status checks) to each repository. Settings are
  the owner's.
- **Preventive action:** KAN-129's scheduled protection check, shared with F-0038 (owner decision
  Q8, 2026-12-08); no new preventive action.
- **Verification:** Each repository returns deletion, non_fast_forward, pull_request and
  required_status_checks on `main`.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#196](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/196)
  (the finding); - EEP #181 (merged 2026-12-07):
  <https://github.com/Drecoder/Engineering_Excellence_Playbook/pull/181>
  - Owner decision Q8 (2026-12-08): severity high.
  - factory-sandbox is added to the register's component list in the projection pull request.
  - **Same pattern as F-0038** (shared fingerprint and rule). It is not recorded as `recurs`: the
    register reserves `recurs` for a finding closed before this one was found
    (`findings_register.v2`, refs.recurs; tests/journal/register.py), and F-0038 was open on that
    date. F-0038's acceptance criteria are unchanged.
- **Status:** open.

## 2026-12-07: Four consumer repositories fail the current gate contract on their KAN-159 repin

- **Rule:** "The floors live in each repository's `.ci/quality.v1.json`; a missing file fails the
  gate closed"; "every service ships an image … a repository that runs nothing declares why instead"
  (AGENTS.md).
- **Problem:** The KAN-159 repin PRs fail the central gates: aws-builder-agent #47 and agent-notepad
  #20 (`.ci/quality.v1.json has no mutation block`), gcp-reviewer-agent #16 (`.ci/quality.v1.json is
  missing`), rig #11 (`every service ships as a container image: set image-target … or
  no-image-reason`).
- **Detection:** A control: the central gates on each repin head.
- **Root cause (DRAFT):** DRAFT: these repositories predate the current gate contract; the repin is
  the first run of the newer checks on their code (CI Rules: consumer repins test each consumer's
  own code).
- **Correction (DRAFT):** DRAFT: add the missing quality blocks or file, and the image declaration
  or `no-image-reason`, then refresh each pin to the current approved gates revision (owner decision
  Q6).
- **Preventive action (DRAFT):** DRAFT: reconcile with KAN-158 (repository onboarding).
- **Verification (DRAFT):** DRAFT: each repin PR's gates pass on its exact head.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#197](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/197)
  (the finding); -
  <https://github.com/Drecoder/aws-builder-agent/actions/runs/47882862203/job/146852482076>
  - <https://github.com/Drecoder/agent-notepad/actions/runs/47883464394/job/146854480972>
  - <https://github.com/Drecoder/gcp-reviewer-agent/actions/runs/47883477678/job/146854328851>
  - <https://github.com/Drecoder/rig/actions/runs/47882887959/job/146852067980>
  - Severity proposed medium (the gate refuses); the owner sets it.
  - **Same pattern as F-0042** (shared fingerprint and rule). It is not recorded as `recurs`: the
    register reserves `recurs` for a finding closed before this one was found
    (`findings_register.v2`, refs.recurs; tests/journal/register.py), and F-0042 was open on that
    date. F-0042's acceptance criteria are unchanged.
- **Status:** open.

## 2026-12-07: gcp-reviewer-agent's bookworm base, pinned by tag, carries zlib1g CVE-2023-45853 (critical)

- **Rule:** Base images are pinned by digest; an image finding is fixed at its source (AGENTS.md
  Container and Supply Chain Rules).
- **Problem:** gcp-reviewer-agent #16's first image scan blocks on `zlib1g@1:1.2.13.dfsg-1
  CVE-2023-45853 (CRITICAL)`, from `node:22-bookworm-slim`, pinned by tag only.
- **Detection:** A control: the central gates' image scan.
- **Root cause (DRAFT):** DRAFT: the bookworm base carries an unfixed zlib1g; the tag pin also
  breaks the digest rule. aws-builder-agent resolved the same CVE (F-0044) by moving to trixie
  pinned by digest.
- **Correction (DRAFT):** DRAFT: `node:22-trixie-slim@sha256:…`, by digest.
- **Preventive action (DRAFT):** DRAFT: a Dependabot `docker` entry.
- **Verification (DRAFT):** DRAFT: the image scan reports no zlib1g finding on the repin head.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#198](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/198)
  (the finding); -
  <https://github.com/Drecoder/gcp-reviewer-agent/actions/runs/47883477678/job/146854168475>
  - Severity proposed medium to match F-0044; the owner sets it.
- **Status:** open.

## 2026-12-07: gcp-reviewer-agent's CI exception EXC-001 expired, exposing a critical IaC finding in its bench corpus

- **Rule:** Exceptions live in a reviewed policy file with an owner and an expiry; scanners see all
  code, fixtures included (AGENTS.md CI and Security Rules).
- **Problem:** gcp-reviewer-agent #16's Trivy job warns `.ci/exceptions.v1.json: EXC-001 not applied
  (expired)` and blocks on `bench/corpus/sovereign-vpc-gcp/modules/network/main.tf
  google_compute_firewall.runner_egress GCP-0035 (CRITICAL)`.
- **Detection:** A control: the central gates' dependency and IaC scan.
- **Root cause (DRAFT):** DRAFT: same pattern as F-0145: the exception expired without warning. Open
  point: whether GCP-0035 is also a real finding in sovereign-vpc-gcp's live network module, not
  only in the corpus copy.
- **Correction (DRAFT):** DRAFT: read the live module first; then fix at source or renew through
  review with an owner and expiry.
- **Preventive action (DRAFT):** DRAFT: shared with F-0145's warning before expiry.
- **Verification (DRAFT):** DRAFT: the Trivy job passes on the repin head with no expired exception.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#199](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/199)
  (the finding); -
  <https://github.com/Drecoder/gcp-reviewer-agent/actions/runs/47883477678/job/146854169206>
  - Severity proposed medium to match F-0145; the owner sets it.
  - **Same pattern as F-0145** (shared fingerprint and rule). It is not recorded as `recurs`: the
    register reserves `recurs` for a finding closed before this one was found
    (`findings_register.v2`, refs.recurs; tests/journal/register.py), and F-0145 was open on that
    date. F-0145's acceptance criteria are unchanged.
- **Status:** open.

## 2026-12-08: GOV-013's AWS statements do not protect the service control policies themselves

- **Rule:** Guardrails cannot be changed or escaped from inside an account or project (GOV-013 in
  schemas/governance_baseline.v1.json; AGENTS.md Governance Rules).
- **Problem:** GOV-013's AWS statements deny organizations:LeaveOrganization and changes to
  governance-* roles. They do not deny organizations:DetachPolicy, DeletePolicy, UpdatePolicy or
  DisablePolicyType, so an SCP's own attachment and content are outside the control. The exposure is
  narrow: SCPs never apply to the management account and these actions are normally
  management-account-only, so only a member account holding delegated administration could reach
  them.
- **Detection:** A person (the owner) directed KAN-52's scope read, and the agent read the
  vendored-baseline contract against it on 2026-12-08.
- **Root cause (DRAFT):** DRAFT: GOV-013 was written for membership and roles, not for the policy
  objects.
- **Correction (DRAFT):** DRAFT: a reviewed playbook change adds the policy-object statement (the
  four actions, Deny unless the principal matches governance-*) to the baseline, staged in dry run
  and promoted per the guardrail rules; the baseline version question (a revision of GOV-013 or a
  new control) is the owner's.
- **Preventive action (DRAFT):** DRAFT: the baseline's adversarially_verified test set gains a
  denied DetachPolicy attempt.
- **Verification (DRAFT):** DRAFT: the baseline validates against its schema; a Genesis plan fixture
  shows the statement; the January live denial test covers it.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#202](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/202)
  (the finding); - KAN-52 (Genesis #31, merged), baseline controls GOV-013 in
  schemas/governance_baseline.v1.json at the Playbook's main.
  - Severity low and the owner's: approved 2026-12-09.
  - Not implemented in KAN-52 (scope set by the owner on 2026-12-08).
- **Status:** open.

## 2026-12-08: No control protects the AWS budget alarm from deletion or change inside an account

- **Rule:** Guardrails are enforced by the cloud control plane from the vendored baseline (AGENTS.md
  Governance Rules); cost limits are set by the Cost standard (03_InfrastructureZone/05_Cost.md).
- **Problem:** KAN-52's scope includes a budget alarm, but nothing stops an account principal from
  deleting or changing it (budgets:ModifyBudget, DeleteBudget and related actions). The governance
  baseline lists no budget control, so a runaway workload could remove its own alarm.
- **Detection:** A person (the owner) directed KAN-52's scope read, and the agent read the
  vendored-baseline contract against it on 2026-12-08.
- **Root cause (DRAFT):** DRAFT: cost protection was never assigned a home; the baseline covers
  security and isolation controls only.
- **Correction (DRAFT):** DRAFT: per the owner's decision of 2026-12-09, budget protection belongs
  in the Cost standard (a reviewed Cost-standard change naming the rule), with enforcement through
  the existing governance controls (an SCP statement carried by the baseline's mechanism, not a new
  approval gate).
- **Preventive action (DRAFT):** DRAFT: the January live denial test for KAN-52 includes a denied
  budgets:DeleteBudget attempt.
- **Verification (DRAFT):** DRAFT: the Cost standard names the rule; a Genesis plan fixture shows
  the enforcing statement; the live test shows the denial.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#203](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/203)
  (the finding); - KAN-52 Jira comment 10399 and Genesis #31 (merged) list the budget alarm as not
  delivered in December.
  - Severity low and placement in the Cost standard: owner decisions of 2026-12-09.
- **Status:** open.

## 2026-12-08: Genesis does not vendor the playbook, so its guardrails cannot be implemented from the vendored baseline

- **Rule:** GOV-* guardrails are implemented only in Genesis, from the vendored baseline; contracts
  have one home, and a copy of a contract blocks (AGENTS.md Governance and Reuse Rules;
  00_UniversalStandards/05_Standards_Distribution.md).
- **Problem:** Genesis has no .playbook/ directory and no sync-playbook-rules workflow, so it cannot
  consume schemas/governance_baseline.v1.json. The AWS statements added by KAN-52 (Genesis #31) are
  written by hand with the baseline's Sids; four other factory repositories already run the sync.
  KAN-76 (generate the SCP and org policies from the vendored baseline) presupposes the vendoring
  but does not list it, and no ticket or finding covers it.
- **Detection:** A person (the owner) directed KAN-52's scope read, and the agent read the
  vendored-baseline contract against it on 2026-12-08.
- **Root cause (DRAFT):** DRAFT: Genesis predates the standards-distribution action and was never
  onboarded to it.
- **Correction (DRAFT):** DRAFT: add the consumer sync workflow and dependabot entry to Genesis
  (owner action: agents have no workflows permission), merge the sync PR that vendors .playbook/,
  then KAN-76 generates the policy from it and retires the hand-written statements. Scheduled after
  G1.
- **Preventive action (DRAFT):** DRAFT: a scheduled check lists factory repositories that lack
  .playbook/, in the same family as KAN-129's protection check.
- **Verification (DRAFT):** DRAFT: .playbook/schemas/governance_baseline.v1.json is present in
  Genesis and byte-identical to the pinned playbook commit; KAN-76's generation runs from it.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#204](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/204)
  (the finding); - Genesis at af45914 has no .playbook/ and no sync workflow (read 2026-12-09);
  agent-notepad, aws-builder-agent, compliance-authority and coqui-tts run it.
  - KAN-76 (Backlog) description; Genesis #31 (merged).
  - Reconciled against F-0035, F-0041, F-0060 and KAN-76: none covers it. Severity medium and the
    link to KAN-76, scheduled after G1: owner decisions of 2026-12-09.
- **Status:** open.

## 2026-12-09: The comprehension evaluation ran at about 14 times its budget, and the budget was not enforced

- **Rule:** An evaluation with a token budget stops at the budget, and its cost is measured including
  fixed harness overhead (AGENTS.md Observability Rules: evidence is telemetry; token records are
  counts, not estimates; AGENTS.md Agent Rules: every agent loop is a Governor with a token budget).
- **Problem:** The bounded comprehension test was planned at about 40k tokens. Four subagent runs
  used about 560k in total, roughly 140k per run. Most of the cost was fixed overhead that every
  subagent loads (system instructions, tool definitions and the repository standards), not the task
  itself. The budget was not enforced because it was set as a planning figure, not a hard limit on
  the run, and was measured against the task prompt and output only.
- **Detection:** A person (the owner) asked for the budget overrun to be recorded and assessed.
- **Root cause (ANALYSIS):** The budget counted only the variable part of each run. Fixed overhead
  was excluded because it was assumed constant and small, and it was never measured from a run with
  no task. No runner-side token limit or abort existed for the subagent, so nothing stopped the runs.
  This is the analysis of the agent that ran the test; it is not yet verified against the run logs.
- **Correction (DRAFT):** Record the actual per-run totals as the baseline. Do not run further
  comprehension tests until the budget covers fixed overhead, which the owner has deferred.
- **Preventive action (DRAFT):** Any evaluation budget must name what it includes. Its figure is
  measured from a zero-task run plus the task, and a run that reaches the budget stops.
- **Verification:** not_verified. No corrected budget or enforced limit has been shown to work.
- **Evidence:** The four subagent runs of the comprehension test on 2026-12-09 (the agent's own
  usage reports, not yet attached as telemetry). Linked to F-0186 only where the cost concerns
  persisting shared intelligence; this finding is otherwise separate.
- **Status:** open. Owner-decided severity: medium, proposed; ticket owner's.

## 2026-12-09: The product-owner intelligence record persists a pointer to its RC1 to RC12 recommendations instead of their content

- **Rule:** A persisted record must hold the decision-relevant content it cites, not only a reference
  to where the content was written (00_UniversalStandards/16_Service_Design_Record.md Recovery
  Objectives; AGENTS.md Observability Rules: a persisted result is evidence only if it is in the
  record). Shared Intelligence lives in the Playbook (F-0186).
- **Problem:** The product-owner intelligence record for the 14-day pilot holds a pointer to the
  Product Owner recommendations RC1 to RC12 instead of their content. A reader who loads only the
  record cannot recover the recommendations, so the record fails the retention requirement of the
  factory_record.v1 pilot.
- **Detection:** A person (the agent's own pilot review, recorded on the owner's direction on
  2026-12-09). Not caught by any control.
- **Root cause (ANALYSIS):** The record was written as a reference to a narrative source rather than
  as a structured record. No contract required the content fields to be present.
- **Correction (DRAFT):** Persist RC1 to RC12 content in the factory_record.v1 record (decision and
  rationale fields), with the source reference kept as a pointer only.
- **Preventive action (DRAFT):** The factory_record.v1 contract makes the content fields required for
  po_intelligence records, and the contract test fails a record that holds only a pointer.
- **Verification:** not_verified. The contract test does not yet include this case.
- **Evidence:** The pilot's product-owner intelligence record (scratchpad pilot set, 2026-12-09);
  linked to F-0186 as the same class (shared intelligence held by reference).
- **Status:** open. Severity medium, proposed; ticket owner's.

## 2026-12-09: The Kappa record for the factory_record skill update cited a ticket key that Jira had not yet assigned

- **Rule:** Every change cites its ticket, and the ticket exists before the work starts (AGENTS.md Work Tracking Rules).
- **Problem:** The Kappa record (first commit of Playbook PR #208) named KAN-163 as the work ticket before any such ticket existed. A Jira search at the time found no ticket for this work. The owner then approved a new intake, and Jira assigned it KAN-163. The work had already started, so the Kappa record's ticket reference was unverified when written.
- **Detection:** A person (the owner's review of the PR's ticket reference). Not caught by any control; the Kappa check verifies the record's digests, not the ticket's existence.
- **Root cause (ANALYSIS):** The ticket reference was written from the planned work, not from a verified key. No step required a Jira lookup before the record was written.
- **Correction:** The Kappa record is not edited, because its commit is history and the record was committed first. PR #208 names the Jira-assigned key and records the sequence in its body.
- **Preventive action (DRAFT):** Before writing a Kappa record's work ticket, confirm the key in the board, and do not record a key that has not been assigned.
- **Verification:** not_verified. No check yet confirms the ticket existed before the work started.
- **Evidence:** Playbook PR #208 (first commit 37f2604, Kappa record); KAN-163 created by the owner's approved intake; F-0152 (the same work-without-ticket class, fixed on 2026-12-02).
- **Status:** open. Recurs F-0152 (work without a ticket). Ticket KAN-163.

## 2026-12-14: Agent pushes run on the owner's credential, and the agent-pr check trusts a commit email the agent sets itself

- **Rule:** Agents author changes under their own App identities, never the person's; agents produce claims, never evidence (AGENTS.md Agent Rules, Security Rules).
- **Problem:** Claude Code and Codex push to the factory repositories with the owner's GitHub credential, so every push actor is the owner. The ddi-factory App opens the pull request (F-0046), and agent-pr refuses commits whose author email is not on an allow-list (F-0096), but that email is set by the agent and is not authentication. The list is copied into four caller files. Codex's email resolves to an unrelated public GitHub account named `codex`, and its commits are unsigned. Claude Code's commits are signed and shown Verified, but every one of them, across four repositories from 2026-11-09 to 2026-12-14, carries the same ed25519 key (SHA256:32dP45eSMmVSt/G/CGvcxl/P+MO3Nwj9xeTh/GSA2wc) registered on the GitHub account `claude`, so the signature proves the commit came through Claude Code, not which session, project or role made it. The Factory cannot independently establish which agent performed an action.
- **Detection:** A person (the owner's Factory-wide identity review, 2026-12-14), confirmed by reading commit verification data through the GitHub API. No control reported it: agent-pr checks the email it was designed to check.
- **Root cause (ANALYSIS):** F-0046 and F-0096 were corrected and verified on attribution metadata (PR author, commit email). Neither correction separated the push credential from the person, and no contract defined which evidence proves an agent's identity, so a metadata check could pass as identity.
- **Correction:** None to running controls in this change. KAN-169 slice 1 adds the agent_identity.v1 contract (four layers: agent identity, authenticated execution identity, ticket/role/session/lease authorization, verifiable provenance), a pure reference evaluator, and vectors that refuse or leave unverified every record whose only evidence is an email, a Verified badge without a registered signer, or the agent's own declaration.
- **Preventive action (DRAFT):** Enforcement is an owner decision for the next KAN-169 slices: agent-pr judges pushes by the contract (signature, signer and push principal from one registry, not copied email lists), and pushes move to identities the person does not hold (per-agent Apps, KAN-69; per-lease tokens, KAN-56, after the registry).
- **Verification:** not_verified. The contract tests prove the specification only; no gate enforces it.
- **Evidence:** Genesis #38 commit 8732800 (Verified, signer `claude`, push actor the owner); factory-orchestrator #32 commits 474822f, 28d2921, 9a00505 (unsigned, author `codex@users.noreply.github.com`); KAN-169 comment 10533 (provider assessment); the identity review <https://claude.ai/artifact/EsP6ms1KN9KoxMKZZj41Bq>; F-0046 and F-0096.
- **Status:** open. Recurs F-0046 and F-0096 (agent-acts-as-person). Ticket KAN-169.

## 2026-12-09: A reporting handoff route can merge without Owner action, and its documentation is stale

- **Rule:** The Builder never authorizes its own release (AGENTS.md#Agent Rules). The current
  approved merge boundary reserves merge decisions for the Owner.
- **Problem:** A reporting handoff path is configured to merge eligible agent-authored records after
  required checks without a human merge action. This conflicts with the active Owner-controlled
  merge boundary. The shared handoff documentation also remains stale: it describes Markdown-only
  naming and the generic agent/ plus ddi-factory path, not JSON handoffs and Copilot's own PR route.
  No automated merge or affected handoff was observed during this reconciliation. Private
  implementation details are intentionally not reproduced in this public intake; the evidence
  reconciliation is linked through KAN-159.
- **Detection:** Reconciled the current approved environment binding and Owner decisions with the
  existing Copilot PR authorization, JSON support, and handoff documentation. The current workflow
  contains an automatic merge operation; the current bindings reserve merge authority to the Owner.
  No matching execution was observed.
- **Root cause (DRAFT):** Draft for Owner: the reporting merge operation remained enabled after the
  applicable merge authority was narrowed to human approval. The reason it remained enabled is not
  independently established.
- **Correction (DRAFT):** Draft for Owner: remove the automatic merge operation while retaining the
  existing schema, identity, exact-head, required-check, and manifest validations; leave an eligible
  PR open for Owner merge. Reconcile the handoff README to distinguish historical Markdown from
  canonical JSON, document Copilot's own PR route, and state the human merge boundary.
- **Preventive action (DRAFT):** Draft for Owner: add a deterministic regression check that prevents
  reporting validation from invoking the merge API, and keep the README aligned with the approved
  bindings and supported record formats.
- **Verification (DRAFT):** Draft for Owner: on the corrected exact PR head, demonstrate that
  validation passes while the PR remains open and no automated merge request is issued; verify the
  README matches the binding; then verify the Owner's merge and read-back of the record and
  manifest.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#209](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/209)
  (the finding); Public rule: Engineering Excellence Playbook AGENTS.md#Agent Rules. Internal source
  reconciliation and authorization references: KAN-159. No qualifying workflow run or automated
  merge was observed.
- **Status:** open.

## 2026-12-09: The agent-pr authorship control (F-0096) refuses Drecoder-authored AI-assisted commits that the Owner's standing authorization of 2026-12-09 directs to be used for Research Lab and Specs work

- **Rule:** Agent work is authored by an agent identity, never as a person (AGENTS.md Agent Rules
  and Security Rules; F-0096 control: the agent-pr workflow refuses any commit not authored by an
  agent identity). The Owner's standing authorization of 2026-12-09 says to use Drecoder for
  AI-assisted commits, pushes and PR creation within approved work scope, while preserving commit
  signing, AI attribution, independent CI, and human-only merge and deletion.
- **Problem:** Two written authorities now disagree about the same action. Specs PR 132 (head
  5b6d0548fadb6b7991eee08204c793cb99e795d5) has commits authored by Drecoder
  <25732951+Drecoder@users.noreply.github.com> with a Co-authored-by copilot-swe-agent[bot] trailer.
  The `open / open` job of the agent-pr caller failed with "commits not authored by an agent
  identity (F-0096): 5b6d054 authored by Drecoder". The control behaved as designed. The gap is that
  the authorization and the control were not reconciled, and the Factory has no recorded rule for
  attributing AI-assisted commits that a human identity pushes. This recurs the F-0096 fingerprint
  (agent-acts-as-person) with a different cause: an explicit authorization, not an agent copying the
  last commit's author.
- **Detection:** Control detected it: Specs PR 132 check `open / open`, run 48254005286, job
  148472057674, log line "##[error]commits not authored by an agent identity (F-0096): 5b6d054
  authored by Drecoder". Other gates on the same head (additive-only authority, Trivy, features map,
  Python) passed. Observed by the agent that opened the PR, 2026-12-09T16:36Z.
- **Root cause (DRAFT):** Hypothesis, not established: the standing authorization was written for
  the absence of a separate Copilot identity (KAN-159 provisioning assessment) and does not state
  how it interacts with F-0096, which was closed on 2026-11-23 on the premise that every agent
  commit is authored by an identity such as ddi-factory[bot]. The authorization neither amends
  F-0096 nor says which authorship signal (author, committer, trailer) satisfies it. Unknown:
  whether the Owner intends the control to apply to Research Lab and Specs PRs, or only to Factory
  repositories that use the agent-pr workflow.
- **Correction (DRAFT):** Proposed for the Owner, to be executed only through the existing
  governance correction process (its own reviewed PR, with its own authorization): 1. Do not waive
  the control, do not change commit authorship to look like an agent, and do not remove the
  Co-authored-by or description-level AI attribution. 2. Owner decides one of: (a) provision the
  approved agent identity (KAN-159 route, existing Copilot cloud agent or ddi-factory) for these
  repositories so commits satisfy F-0096; or (b) amend the governing rule and control through a
  reviewed PR to define an explicit, attributable human-pushed AI-assisted route (named
  repositories, required trailer, required PR disclosure), with the control checking those signals
  instead of ignoring them. 3. Until decided, treat the specs PR 132 `open / open` check as an
  unresolved control failure, not a pass.
- **Preventive action (DRAFT):** When an Owner authorization touches an existing control, reconcile
  it with the register and the control tests before use (acceptance: the authorization names the
  control it modifies or states that it does not; a test case in tests/gates/agent-pr/cases.sh
  covers the approved route and a designed-to-fail case covers an unlisted one).
- **Verification (DRAFT):** Independent evidence required for closure: the chosen route is merged
  through a reviewed PR; the agent-pr control passes on a commit made by that route on its exact
  head; a designed-to-fail case still refuses an unattributed human-authored commit; attribution
  (trailer and PR disclosure) is present on the passing commit.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#210](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/210)
  (the finding); - Specs PR 132, head 5b6d0548fadb6b7991eee08204c793cb99e795d5:
  <https://github.com/Drecoder/software-factory-specs/pull/132>
  - Run 48254005286, job 148472057674:
    <https://github.com/Drecoder/software-factory-specs/actions/runs/48254005286/job/148472057674>
  - Register row F-0096 (fixed 2026-11-23, fingerprint agent-acts-as-person); related open CAPA 175
    (update-branch merge commits, a different fingerprint) and 96
  - Owner standing authorization, 2026-12-09 (session instruction); no credentials, permissions or
    identities were modified
- **Status:** open.

## 2026-12-14: Cloud agent sessions cannot retrieve Stakeholder Relay snapshot artifacts, because GitHub redirects each artifact download to a per-run Azure Blob host that the session egress allowlist does not cover

- **Rule:** Discovery evidence must come from the verified snapshot and not be reconstructed (OSS
  Lab onboarding brief: "Never reconstruct missing evidence from assumptions"). Network permissions
  stay narrow. On 2026-12-14 the Owner said not to authorize a wildcard such as
  `*.blob.core.windows.net` to avoid repeated prompts.
- **Problem:** The Owner-dispatched Relay run 49374203327 (workflow_dispatch on main 8c9da15)
  succeeded on all 20 requested repositories and produced artifact 16801416665
  (`oss-snapshot-49374203327-1`, 4,775,933 bytes, digest
  sha256:8eeacf9a148ce8f270df66fed4cacb79fb1f601b926097f8ecfb6eae92fdeff3). The agent could not
  download it. `GET repos/Drecoder/stakeholder-relay/actions/artifacts/16801416665/zip` returns
  GitHub's official 302 to `productionresultssa8.blob.core.windows.net`, and the session proxy
  refuses that host. The same thing happened earlier the same day: branch run 49365572181 redirected
  to `productionresultssa6.blob.core.windows.net`. The storage host changes from run to run, so
  approving one host at a time does not hold, and the Owner ruled out the wildcard. As a result, the
  snapshot reaches the agent only when the Owner downloads it by hand.
- **Detection:** A control caught it: the session egress proxy refused both blob hosts (2026-12-14,
  around 19:40Z). The Owner then denied the per-host environment change and chose a manual download.
- **Root cause (DRAFT):** This is a hypothesis, not yet established. Relay publishes its output only
  as an Actions artifact. GitHub serves that artifact from storage hosts it picks per run, and those
  hosts are outside the stable GitHub API and raw hosts that the session allowlist covers.
- **Correction:** For now, the Owner downloads the ZIP by hand and puts it in the workspace. The
  agent then checks the file against the run's artifact digest before using it. No network
  permissions were added.
- **Preventive action (DRAFT):** Draft for the Owner. Pick one route through a reviewed change.
  Option (a): Relay commits or releases the snapshot somewhere the agent can already read, such as a
  branch or raw.githubusercontent.com, and records the digest. Option (b): the agent's session gets
  a documented, narrow artifact-retrieval route. Acceptance: a cloud session gets the snapshot for a
  new run without a manual step and without a wildcard host.
- **Verification:** Required before this can close: a later Relay run's snapshot is retrieved by an
  agent session through the chosen route, and its sha256 matches the run's artifact digest. Until
  then, each run that needs a manual download counts as a recurrence.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#219](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/219)
  (the finding); - Run 49374203327:
  <https://github.com/Drecoder/stakeholder-relay/actions/runs/49374203327>
  - Run 49365572181 (the earlier sa6 redirect):
    <https://github.com/Drecoder/stakeholder-relay/actions/runs/49365572181>
  - Related but different: F-0095 (a stopped download) and F-0186 (GitHub as the only authoritative
    copy)
- **Status:** open.

## 2026-12-14: OSS Lab discovery has no written search and funnel method: agents screened about 2% of the eligible inventory, mostly in label queues already crowded with competitors, used a filter that the standard does not contain, and kept no per-issue rejection reasons

- **Rule:** The governing playbook rule is the OSS Contribution Discovery skill; the factory
  standard it applies is software-factory-specs
  sub-factories/oss-lab/wip-control-procedure.md#Readiness. Readiness requires 10 qualified
  stakeholder engagement opportunities a day, judged by the existing screening standard: verified
  upstream issue and contribution policy, ownership and competing-PR checks, observed defect,
  Fowler, Principal and Interest, MoSCoW, RICE. A shortage is reported with its cause, and the
  standard is never lowered.
- **Problem:** December 14 ended at 0 of 10. The Owner asked for a process assessment, and it found
  four gaps:
  1. **Coverage.** 317 unique issues were screened. That is 1.7% of the 18,652 open issues on the 18
  GitHub-tracked stakeholders, and about 2.2% of the roughly 14,400 that are contribution-eligible.
  2. **Search strategy.** Most screens drew on `help wanted` and `good first issue` queues. Those
  queues are where competing PRs and claims pile up. In the agent's label-queue round, 14 of 15
  issues were rejected for a competing PR or claim, and none qualified. A recency-first search for
  triaged bugs opened since 2026-11-30, with no linked PR, turned up 4 unclaimed issues with no PR
  out of 9 checked. 3. **Criterion drift.** The agent rejected 66 of 134 triaged issues (49%) as
  "NO-MAINTAINER-INVITE". A maintainer invitation is a FastAPI-specific policy, not part of the
  global standard. When 8 of those 66 were re-screened under the written standard, 1 became an
  outreach candidate, so the outcome was mostly right but for the wrong reason. 4. **No dedupe
  trail.** The Dec 14 ledger records 285 keys, but per-key rejection reasons exist for only 9 of the
  151 deeper screens. In one session 3 of 35 issues were screened a second time.
- **Detection:** The Owner noticed (2026-12-14T20:34Z) that the target kept being missed and asked
  for a funnel and a 5W1H analysis. The figures come from
  `daily-scrum/oss-sub-factory/codex/2026-12-14/stakeholder-outreach-shortlist.md`,
  `claude/2026-12-14/unscreened-134-triage.tsv`, and GitHub search counts taken 2026-12-14 ~20:35Z.
- **Root cause (DRAFT):** This is a hypothesis. The standard defines what counts as qualified but
  not how to search: no inventory sampling, no recency strategy, no coverage measure, and no ledger
  format. Each session improvises queries under a 60 per hour unauthenticated API budget, and the
  Relay snapshot, which would cover the bulk inventory, could not be read (F-0219).
- **Correction:** 1. Re-screen the 66 NO-MAINTAINER-INVITE issues under the written standard. The
  corrected criterion counts as materially new evidence for this. 2. Record a rejection reason for
  every screened key in the daily ledger.
- **Preventive action (DRAFT):** Draft for the Owner: add a short discovery-method paragraph to
  wip-control-procedure.md through a reviewed PR. It would cover:
  - recency-first triaged-bug and docs queries for each stakeholder, ahead of label queues
  - a coverage figure in each shortage report (screened ÷ eligible open issues)
  - one rejection-reason code per key in the ledger, checked before any screen
  - stakeholder-specific gates applied per stakeholder, never globally
  Acceptance: a shortage report shows the funnel and its coverage, and no ledger key is screened
  twice without new evidence.
- **Verification:** To close: two consecutive reporting days with funnel and coverage in the
  shortlist, zero duplicate screens in the ledger, and a stakeholder-specific gate applied only to
  its own stakeholder.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#222](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/222)
  (the finding); - Assessment of the Dec 14 discovery process (Claude Doc, linked in the OSS Lab
  thread)
  - Related: F-0219 (the Relay snapshot cannot be read, which limits acquisition)
- **Status:** open.

## 2026-12-25: The Builder and the Reviewer never exported their logs, and no log line carried a trace ID

- **Rule:** Every service emits traces, metrics and logs over OTLP, and every log line carries
  `trace_id` and `span_id` (`AGENTS.md`, Observability Rules).
- **Problem:** In both services, log lines were written to standard output only. None reached the
  OTLP collector, and none carried a `trace_id`, so a log line could not be linked to its trace.
  Nothing reported the gap.
- **Detection:** An agent ran each service against a local OTLP collector while working through the
  owner's review of aws-builder-agent #32, and saw traces and metrics arrive without logs. No
  control caught it: the existing tests checked the trace shape in memory, not what reached a
  collector.
- **Root cause:** `pino` is imported as an ES module. OpenTelemetry can patch an ES module only
  through its loader hook, and neither service registered that hook, so the log instrumentation was
  enabled but never applied.
- **Correction:** `src/telemetry/bootstrap.ts` registers the hook, for `pino` only, before the
  application loads: aws-builder-agent #51 and gcp-reviewer-agent #17.
- **Preventive action:** `test/telemetry-export.e2e.test.ts` in both repositories compiles the
  service, runs it against a local OTLP collector, and requires the log line, the trace and the
  metrics to arrive with the same trace ID. The TypeScript gate runs it on every pull request.
- **Verification:** The test fails when the hook is removed and passes with it. It passed in the
  TypeScript gate of both pull requests, and again on both merged `main` branches (3b60037 and
  a796b9e) on 2026-12-26. Not verified: export to a collector over TLS.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#231](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/231)
  (the finding); [aws-builder-agent #51](https://github.com/Drecoder/aws-builder-agent/pull/51),
  gate run [51836444766](https://github.com/Drecoder/aws-builder-agent/actions/runs/51836444766);
  [gcp-reviewer-agent #17](https://github.com/Drecoder/gcp-reviewer-agent/pull/17), gate run
  [51837897760](https://github.com/Drecoder/gcp-reviewer-agent/actions/runs/51837897760). Related:
  F-0006 (the telemetry setup is copied across services, which is why both had the defect).
- **Status:** open.

## 2026-12-25: A Builder or Reviewer run that ended normally lost the telemetry it had not yet sent

- **Rule:** Every service emits traces, metrics and logs over OTLP, and a verification result counts
  only when it exists as telemetry (`AGENTS.md`, Observability Rules).
- **Problem:** OpenTelemetry sends telemetry in batches. A run that ended normally exited without
  sending its last batch, so a short run lost all of its traces and metrics, and a longer one lost
  its final part. Nothing reported the loss.
- **Detection:** An agent found it while testing the log export correction against a local OTLP
  collector: nothing arrived from a short run. No control caught it.
- **Root cause:** Only the SIGTERM and SIGINT handlers shut the SDK down. That suits a long-running
  service, but both agents run one task and exit, a path that never flushed.
- **Correction:** `src/telemetry/bootstrap.ts` also flushes on `beforeExit`: aws-builder-agent #51
  and gcp-reviewer-agent #17. A failed flush does not change the run's exit code.
- **Preventive action:** `test/telemetry-export.e2e.test.ts` in both repositories lets the run end
  normally and requires its log line, trace and metrics to reach the collector. The TypeScript gate
  runs it on every pull request.
- **Verification:** The test fails when the flush is removed and passes with it. It passed in the
  TypeScript gate of both pull requests, and again on both merged `main` branches (3b60037 and
  a796b9e) on 2026-12-26. With a collector that refuses connections the run exits at once; with one
  that never answers it exits after about 10 seconds. Not verified: export to a collector over TLS.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#232](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/232)
  (the finding); [aws-builder-agent #51](https://github.com/Drecoder/aws-builder-agent/pull/51),
  gate run [51836444766](https://github.com/Drecoder/aws-builder-agent/actions/runs/51836444766);
  [gcp-reviewer-agent #17](https://github.com/Drecoder/gcp-reviewer-agent/pull/17), gate run
  [51837897760](https://github.com/Drecoder/gcp-reviewer-agent/actions/runs/51837897760). Related:
  F-0006 (the telemetry setup is copied across services, which is why both had the defect).
- **Status:** open.

## 2026-12-25: A signal during the final telemetry flush made a failed Builder run exit as a success

- **Rule:** Agents fail closed, and a run that gives up ends in a terminal failed state
  (`AGENTS.md`, Agent Rules). The exit code is how a caller reads that state.
- **Problem:** The signal handler ended the process with an explicit exit code 0. Once a finished
  run stayed alive to send its last telemetry (aws-builder-agent #51), up to about 10 seconds when
  the collector never answers, a SIGTERM or SIGINT in that window replaced the run's failure code
  with 0. The Builder's `main` had this from 2026-12-25 to 2026-12-26. The Reviewer had the same
  handler, but its flush and this correction merged together, so its `main` never had the window.
- **Detection:** An agent found it while answering the owner's review of aws-builder-agent #51, and
  reproduced it by sending SIGTERM during the flush: exit code 3 became 0. No control caught it, and
  #51 had merged with every gate green.
- **Root cause:** The handler called `process.exit(0)`, which overrides the exit code the run has
  already set. It was harmless while a finished run exited at once. The flush added in #51 opened
  the window, and #51 did not re-check the handler against it.
- **Correction:** The handler calls `process.exit()` without a code, so the run's own exit code
  stands: aws-builder-agent #52, and gcp-reviewer-agent #17 for the same handler there. A run
  stopped by a signal before it has set a code still exits 0, as before.
- **Preventive action:** `test/bootstrap.test.ts` in both repositories sends a signal while a failed
  run is flushing and requires the run's exit code to be kept. The TypeScript gate runs it on every
  pull request.
- **Verification:** The test fails with the old handler and passes with the new one. Live, with a
  collector that never answers and SIGTERM sent during the flush, exit code 3 stays 3. The test
  passed in the TypeScript gate of both pull requests, and again on both merged `main` branches
  (3b60037 and a796b9e) on 2026-12-26. Not verified: SIGTERM and SIGINT arriving together.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#233](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/233)
  (the finding); [aws-builder-agent #52](https://github.com/Drecoder/aws-builder-agent/pull/52),
  gate run [51837908993](https://github.com/Drecoder/aws-builder-agent/actions/runs/51837908993);
  [gcp-reviewer-agent #17](https://github.com/Drecoder/gcp-reviewer-agent/pull/17), gate run
  [51837897760](https://github.com/Drecoder/gcp-reviewer-agent/actions/runs/51837897760).
- **Status:** open.

## 2026-12-25: The notepad sent telemetry over an unencrypted endpoint after logging that it refused to

- **Rule:** TLS 1.2+ on every connection, telemetry included (`AGENTS.md`, Security Rules). A
  passing suite counts only if its tests could fail (`AGENTS.md`, Test Quality Rules).
- **Problem:** Outside local, the notepad logged that it refused a non-TLS telemetry endpoint, then
  sent traces and metrics to it. A plaintext endpoint set for one signal only was never checked, and
  a remote address that merely contained "localhost" counted as this machine. The defect was on
  `main` until 2026-12-26. No deployment is known to have used a plaintext endpoint.
- **Detection:** The owner's review of agent-notepad #26 asked about TLS, and an agent traced the
  answer to this defect. No control caught it: the tests checked the refusal decision, not what the
  SDK then did, and the start-up file was excluded from coverage.
- **Root cause:** On refusal, `src/bootstrap.ts` started the OpenTelemetry SDK with an empty
  configuration. The SDK fills anything left out from the environment, which still held the refused
  endpoint.
- **Correction:** On refusal, traces, metrics and logs are each set explicitly to no exporter. The
  policy checks every endpoint variable the SDK reads and matches local host names exactly:
  agent-notepad #27.
- **Preventive action:** `test/bootstrap.test.ts` runs the real start-up file against a plaintext
  listener and requires that nothing arrives. No file under `src` is excluded from coverage any
  more, so the quality gate measures every change to the start-up file (agent-notepad #28 and #27).
- **Verification:** With `main`'s earlier source, 4 of the new tests fail and the listener receives
  traces and metrics. With the fix, all 45 tests pass. All 66 mutants in the two changed files are
  killed when run one at a time locally. Every gate passed on #27. Not verified: export to a real
  collector over TLS.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#236](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/236)
  (the finding); [agent-notepad #27](https://github.com/Drecoder/agent-notepad/pull/27), merged as
  de5a829; [agent-notepad #28](https://github.com/Drecoder/agent-notepad/pull/28), merged as
  501d82c.
- **Status:** open.

## 2026-12-28: The CRAP gate blocked valid pull requests that delete a file's first line or rename a module, because its own request broke the Policy Engine's contract

- **Rule:** The central CI tests each producer's real output against every consumer's vendored
  schema (`AGENTS.md`, Reuse Rules). The factory tests itself, with fixtures that run the real gate
  (`AGENTS.md`, CI Rules).
- **Problem:** The CRAP gate builds a `policy_evaluation_request.v1` and hands it to the Policy
  Engine. For two ordinary changes that request broke the contract, so the engine blocked with
  QP-001 only after the full measurement, up to 45 minutes of paid CI. A deletion at the top of a
  file was sent with line 0, though the contract asks for at least 1. A renamed module was sent
  without its old path. The gate failed closed, so no change was admitted wrongly.
- **Detection:** The Policy Engine's schema check refused the request on a factory-orchestrator pull
  request (#50), and an agent traced the block to the gate instead of the change. The rename case
  was found while the first was being verified.
- **Root cause:** The request step copied Git's hunk numbers and file status as they are. Git
  numbers a deletion at the top of a file as line 0, and names a renamed file only by its new path
  unless both are read. The gate's fixtures held no change of either kind, so its self-test never
  built such a request.
- **Correction:** sovereign-vpc-gcp #109: the start line is at least 1, a rename carries its old
  path, and the merge base also mutates the renamed module under its old name, so its ratchet has a
  baseline. No threshold, floor or rule changed.
- **Preventive action:** `tests/gates/crap/cases.sh` gained one case for each change, run against
  the real gate on every change to it. Both fail on the earlier gate.
- **Verification:** Both new cases blocked with QP-001 on the gate as it was on `main` (50e0d37) in
  a local run with a stand-in for docker, and pass with the fix. The gate's self-test passed in CI
  on the merged revision. Callers get the fix only when they repin to ea61482 or later. Not
  verified: a consumer pull request of either kind on the repinned gate.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#241](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/241)
  (the finding); [sovereign-vpc-gcp #109](https://github.com/Drecoder/sovereign-vpc-gcp/pull/109),
  revision a8d709c, merged as ea61482; [gates self-test, run
  52255437831](https://github.com/Drecoder/sovereign-vpc-gcp/actions/runs/52255437831).
- **Status:** open.

## 2026-12-28: Four services accepted an unencrypted telemetry endpoint when its address contained "localhost" or was set for one signal only

- **Rule:** TLS 1.2+ on every connection, telemetry included (`AGENTS.md`, Security Rules).
- **Problem:** Outside local, the Builder, the Reviewer, the compliance authority and the narration
  job refuse a non-TLS telemetry endpoint. The check admitted two that it must refuse: a remote
  address that merely contained "localhost", and a plaintext endpoint set for traces, metrics or
  logs only, which was never read. The Builder and the Reviewer also accepted `HTTPS://` in
  capitals, which their gRPC exporter does not recognise as TLS. Each needs a misconfigured
  endpoint, and no deployment is known to have had one.
- **Detection:** While registering F-0236, an agent ran the same cases against the other services'
  checks. No control caught them: the tests covered only a plain remote address and a plain local
  one.
- **Root cause:** The telemetry setup is copied into each service (F-0006), so the notepad's defects
  existed in every copy. Each copy searched the address for the word "localhost" instead of
  comparing the host name, and read only the general endpoint variable.
- **Correction:** Each check reads all four endpoint variables, compares the host name exactly, and
  accepts only a lowercase `https://` as TLS: aws-builder-agent #53, gcp-reviewer-agent #19,
  compliance-authority #29 and coqui-tts #28.
- **Preventive action:** Each service's tests now cover look-alike hosts, an endpoint set for each
  single signal, and other spellings and schemes. KAN-7 lists the five copies of the check, so a
  shared package replaces all of them.
- **Verification:** In each service the new tests fail on the earlier source and pass with the fix,
  and every gate that applies passed on each pull request. Each merge commit has the same content as
  the tested head. Not verified: export to a real collector over TLS.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#243](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/243)
  (the finding); [aws-builder-agent #53](https://github.com/Drecoder/aws-builder-agent/pull/53),
  merged as 48b0c93; [gcp-reviewer-agent
  #19](https://github.com/Drecoder/gcp-reviewer-agent/pull/19), merged as 115466d;
  [compliance-authority #29](https://github.com/Drecoder/compliance-authority/pull/29), merged as
  e358eee; [coqui-tts #28](https://github.com/Drecoder/coqui-tts/pull/28), merged as 615609b.
- **Status:** open.

## 2026-12-29: The CRAP gate blocked tested source files that declare no function, because its module list came only from per-function records

- **Rule:** The Policy Engine decides from normalized metrics for every changed path, and a changed
  path must be measured or excluded with a reason
  (`00_UniversalStandards/17_Quality_Policy_Engine.md`, QP-005). The factory tests itself, with
  fixtures that run the real gate (`AGENTS.md`, CI Rules).
- **Problem:** The CRAP gate blocked a change that adds or edits a source file with no function in
  it, such as an entry shim or a table of constants, even when the tests covered the file fully. It
  reported QP-005, "neither measured nor excluded", only after the full measurement. The gate failed
  closed, so no change was admitted wrongly.
- **Detection:** An agent ran the gate locally on the commits of factory-orchestrator #53 and got
  QP-005 for `src/lambda.mjs`, which the same run's coverage report showed at 100%. It traced the
  block to the gate instead of the change.
- **Root cause:** The normalizer built its module list only from the per-function complexity
  records. A file without functions has none, so it never became a module, although
  `quality_metrics.v1` and the policy both allow a module with an empty function list. The gate's
  fixtures held no such file, so its self-test never met the case.
- **Correction:** sovereign-vpc-gcp #115: a source file without functions counts as measured when
  the tests ran at least one of its lines. A file no test ran still blocks. No threshold, floor,
  policy or contract changed.
- **Preventive action:** `tests/gates/crap/cases.sh` gained a tested file without functions, which
  must pass, and an untested one, which must block, both run through the real gate. A third case
  checks the normalizer alone on files that ran, never ran, have no lines, or have no record.
- **Verification:** The passing case blocked with QP-005 on the gate as it was on `main` (6491042)
  in a local run in the pinned image, and passes with the fix. The gate's self-test passed in CI on
  the merged revision. Callers get the fix only when they repin to 42c3d56 or later. Not verified: a
  consumer pull request with such a file on the repinned gate. Not covered: a changed file that
  holds only TypeScript types has nothing to run, so it still blocks.
- **Evidence:**
  [Drecoder/Engineering_Excellence_Playbook#245](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/245)
  (the finding); [sovereign-vpc-gcp #115](https://github.com/Drecoder/sovereign-vpc-gcp/pull/115),
  revision e542129, merged as 42c3d56; [gates self-test, run
  52590873136](https://github.com/Drecoder/sovereign-vpc-gcp/actions/runs/52590873136).
- **Status:** open.
