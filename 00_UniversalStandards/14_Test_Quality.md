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
  to its baseline and to the zones (`17_Quality_Policy_Engine.md`). A whole repository is mutated on
  request, never on a schedule: when the way its tests run changes, or before its floor is raised.
  There the **mutation score** is a metric with a floor. A scheduled run repeats the same result while
  nothing changes, at the full cost below.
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

## Agentic Workflow Verification and Evaluation

Apply this standard to executable agentic workflows in the parent Factory and every sub-factory,
including LangChain components, LangGraph graphs and equivalent orchestration frameworks.
Governed automation is the objective; the workflow must preserve the existing authorization
boundaries. Traditional test quality, independent CI and evidence requirements remain in force.

### Agentic testing pyramid

Use the smallest effective test for each invariant, then test composition and the deployed
execution boundary where required. Model capability evaluation complements software verification.

| Level (base to peak) | Required verification |
| --- | --- |
| Node and unit | Deterministic logic, state input and output, tool contracts, preconditions and postconditions |
| Contract and integration | Actual approved skill selection, execution behavior, schema and adapter compatibility, evidence persistence and independent read-back |
| Graph and trajectory | Feasible edges, ordering constraints, branches, bounded loops, interrupts, checkpoints and authorized continuation |
| Agent evaluation | Model-dependent decisions, tool selection, task quality and regressions against versioned representative cases and declared acceptance criteria |
| End-to-end acceptance | Complete authorized workflow paths on the relevant environment, including external boundaries and human decisions |

### Coverage and acceptance

- Map every implemented node and feasible conditional transition to one or more executable tests
  with meaningful assertions. Maintain a revision-matched coverage inventory identifying stages,
  transitions, expected behavior, test identifiers and evidence. The target is 100% of these
  implemented nodes and feasible edges, not every possible loop count or combination of paths.
- For each stage, exercise applicable success, negative, missing or stale evidence, denied
  authorization, timeout, failure and recovery conditions. Test required sequencing, no forbidden
  side effects, bounded retries, idempotency and checkpoint/resume across execution boundaries.
  Document why a condition or transition is infeasible or inapplicable; unknown is not covered.
- Test selection of the approved skill revision and its inputs, outputs and actual required
  behavior. A mock that returns a disposition establishes routing only; it does not establish
  CAPA execution, evidence persistence, adapter integration or successful remediation. Use
  controlled fixtures for deterministic checks and authorized representative integrations for
  boundary behavior. Read back material effects through their authorized route.
- Keep deterministic authorization, policy, schema and state assertions separate from
  model-dependent evaluations. For probabilistic behavior, version the evaluation cases,
  criteria, model and prompt or skill revision; record thresholds, outcomes, cost and uncertainty
  as applicable. Bound evaluation runs by an approved budget, including fixed overhead, and stop
  at the limit. Accuracy scores or model judges cannot override deterministic controls.
- Use the existing acceptance-test and CAPA rules: test approved implemented behavior, record and
  reconcile missing coverage, and do not introduce permanently failing roadmap tests. Existing
  uncovered behavior belongs in an approved corrective work item or rollout. Never label an
  uncovered stage or unverified integration operational.
- Run affected tests via the existing central gates on changes or explicit requests, not on a
  new schedule. Preserve independent evidence on the exact revision, with trace/run references
  where available. Reuse valid unchanged evidence and keep Owner-controlled promotion and
  authorization unchanged.

LangChain's [graph testing guide](https://github.com/langchain-ai/docs/blob/main/src/oss/langgraph/test.mdx),
[agent evaluations](https://docs.langchain.com/oss/python/langchain/test/evals) and
[Deep Agents evaluation practices](https://www.langchain.com/blog/how-we-build-evals-for-deep-agents)
inform the approach. The standard is framework- and provider-neutral; it does not require a new
evaluation service, external publication, additional permissions or a new CI workflow.

---

## Principle

Count a test only if it could fail, measure whether the suite notices wrong code, and treat a flaky
test as a bug.
