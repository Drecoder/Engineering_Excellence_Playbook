# Test Quality

*A passing suite is evidence only if the tests could have failed.*

Tests are the evidence behind every merge, every autonomy promotion, and every claim that work is
done. This standard covers how good that evidence is. File-level test anti-patterns are the
`AP-TEST-*` rules in `schemas/antipatterns.v1.json`; the measurements below are pipeline checks.

---

## 1️⃣ Tests That Can Fail

- **No committed `.only` or `.skip`.** A focused test silently disables the rest of the file; a
  skipped one stops checking its behavior with no record of why (`AP-TEST-001`, `AP-TEST-003`). A
  test that must wait links an issue with an owner and a date.
- **Every test asserts.** A test without an assertion passes whatever the code does
  (`AP-TEST-002`).
- **Expected failures are asserted precisely:** `pytest.raises` with `match=` or a specific type,
  never an assertion inside `except`, never `assert False` (`AP-TEST-004`–`006`).
- **Acceptance tests follow the work, not the roadmap.** A test for unbuilt work fails for no defect,
  so a protected branch that carries one is red by design and every merge needs an exception. A
  capability's acceptance test is committed failing in the pull request that builds it; until then
  the requirement lives in its ticket. A test made redundant by a stronger one is removed, and a
  deferred or retired criterion links the product decision behind it. Found in Genesis, where
  empty-module checks for future clouds and unticketed apps kept `main` red
  ([EEP #152](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/152)).

## 2️⃣ Coverage: a Floor, Not a Goal

- The pipeline measures **changed-line coverage** on every pull request. Changed lines without a
  test reaching them are reported, and the Reviewer's features record them (`features.v1`
  `structure.untested`).
- A repository sets a coverage floor and the pipeline holds it; coverage is never raised by tests
  that assert nothing, which is why `AP-TEST-002` exists. The floors are committed as
  `.ci/quality.v1.json` (`schemas/quality.v1.schema.json`): the total-coverage floor blocks, the
  changed-line target is reported, and a floor is lowered only through a reviewed pull request.

## 3️⃣ Mutation Testing: Do the Tests Notice?

- Coverage shows code ran; **mutation testing** shows the tests would notice if it were wrong. A
  mutation tool (Stryker for TypeScript, mutmut for Python, or equivalent) changes the code in small
  ways and checks that a test fails.
- It runs on the modules a pull request changes, where the Policy Engine holds each module's score
  to its baseline and to the zones (`17_Quality_Policy_Engine.md`). Run applicable mutation
  verification on relevant source, test, dependency, configuration, or verification-tool changes.
  Verify the full applicable mutation population before release or promotion against the repository's
  **mutation score** floor. Independent verification and all applicable thresholds remain mandatory.
- Whole-repository mutation testing is event-driven. An unchanged revision may reuse valid
  independent mutation evidence only when the repository, relevant source and test inputs, dependency
  and configuration inputs, verification toolchain, parameters and policy are unchanged, and the
  evidence is attributable, complete, successful and applicable. Missing, failed, stale or incompatible
  evidence requires verification. Reuse does not waive fresh full verification before release or
  promotion, or any other applicable exact-head CI check.
- Surviving mutants on critical paths (authorization, money, data deletion) are findings.
- **Cost is mutants × the cost of one test run.** Mutation testing reruns the tests once per mutant,
  so two levers matter, and they multiply: how many mutants a change touches (module boundaries:
  a cohesive module keeps a change's mutation scope to what it changed) and what one run costs
  (process start-up, imports and repeated set-up, often far more than the tests themselves).
  Measure both before raising a timeout or adding runners (`AGENTS.md` CI Rules).
- **State the evidence level of an efficiency claim:** locally demonstrated, projected, or verified
  in independent CI. Only the last counts as evidence (`AGENTS.md` Agent Rules: agents produce
  claims). From [EEP #155](https://github.com/Drecoder/Engineering_Excellence_Playbook/issues/155),
  factory-orchestrator, 2026-12-02:

  | Change | Result | Evidence level |
  | --- | --- | --- |
  | Run the suite in one process instead of one per test file | 8 min 53 s → 55 s for 123 mutants; same 122 killed, same line coverage | Locally demonstrated |
  | The same change in the central gates (PR #14 after PR #16) | 485 mutants: 49 min 20 s (Nov 30) → 6 min 8 s, and the merge base's 480 in 6 min 0 s in the same job; CRAP job cancelled at 90 min → 13 min 22 s; mutation 91.91% against the 0.74 floor | Verified in independent CI ([run 47008591368](https://github.com/Drecoder/factory-orchestrator/actions/runs/47008591368)), one run |
  | Split `orchestrator.ts` along its responsibilities | About 485 → 180 mutants for the change in PR #14 | Projected from a dry run |

  The single-process run also found three rethrow paths no test reached, which the per-file run had
  reported as covered: a change to how tests run is checked against coverage both ways.

## 3️⃣a CRAP and the Policy Engine

- Coverage alone misses risky code that is simple to cover, and complexity alone misses code that
  is complex but well tested. **CRAP** combines them: CC² · (1 − Cov)³ + CC, per function.
- The Policy Engine (`17_Quality_Policy_Engine.md`) applies CRAP, complexity, coverage, mutation and
  dependency findings to a pull request: ratchets against the merge base for existing code, limits
  for new functions, and green, yellow and red zones for new and changed code. Its decision is
  PASS, BLOCK or QUARANTINE.
- The floors in `.ci/quality.v1.json` stay: they hold a whole repository, the engine holds each
  change.

## 4️⃣ Determinism

- Tests do not depend on wall-clock time, network services outside the test, ordering between
  tests, or shared state; a flaky test is a defect, rerun once at most and then fixed or quarantined
  with an owner (`06_AgentZone/01_Agent_Standards.md`, build-failure routing).
- Test evidence counts only as telemetry, like every other verification
  (`AGENTS.md` → Observability Rules).

---

## Principle

Count a test only if it could fail, measure whether the suite notices wrong code, and treat a flaky
test as a bug.
