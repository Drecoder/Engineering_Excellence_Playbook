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
  to its baseline and to the zones (`17_Quality_Policy_Engine.md`), and nightly on a whole
  repository, where the **mutation score** is a metric with a floor.
- Surviving mutants on critical paths (authorization, money, data deletion) are findings.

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
