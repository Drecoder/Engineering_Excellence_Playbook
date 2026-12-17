# OSS Sub-Factory Delivery Baseline

**Maturity:** Documented architecture pending operational validation.

This baseline describes the reusable delivery path for an OSS sub-factory. Project extensions contain upstream requirements, commands, authorized workspace references, and evidence. The [Software Factory standard](01_Software_Factory.md) governs shared controls and capability promotion. Sub-factories schedule authorized work independently within their own WIP limits and shared capacity, budget, and access controls.

## Architectural Overview

EEP owns the reusable delivery contract. Each sub-factory owns its approved project extension, evidence and execution schedule. Shared governance, resource limits and independent CI apply across workspaces. DuckDB #28082 is the first proposed validation case.

```mermaid
flowchart LR
    E["Canonical EEP requirements"] --> O["Existing onboarding procedure"]
    E --> S["Skills and reviewed environment pins"]
    O --> P["Project extension and private workspace"]
    S --> P
    G["Genesis and Owner authorization"] --> P
    P --> C["Shared independent CI"]
    C --> R["Owner review"]
    R -->|Authorized human submits| U["Public upstream review"]
    C -->|Qualifying failure| F["Existing CAPA and Shared Intelligence"]
    U -->|Traceable maintainer feedback| F
    F -->|Approved reusable lesson| E
```

## Illustrated Execution Narrative

### Scene 1: Onboard and select an opportunity

Record the exact repository, upstream policy and versioned standards, private workspace and evidence ownership. Check acquisition policy before activation, and route public artifacts by project. Existing discovery combines OSS1 external opportunities, OSS2 CAPA findings and OSS3 Owner-validated capability gaps. Consolidate only when the underlying change matches. Prioritize incident, dependency, improvement and opportunity in that order. Registration, acquisition and contribution clearance are distinct. Independently supported OSS2 and OSS3 evidence can proceed through selection while public acquisition is incomplete or inactive, subject to project policy and authorization.

```mermaid
flowchart TD
    A["Register intake and review upstream requirements"] --> B{"Acquisition permitted and activated?"}
    B -->|No| C["Keep registered and inactive"]
    B -->|Yes| D{"Acquisition evidence complete?"}
    D -->|No| E["Retain incomplete evidence and reconcile"]
    D -->|Yes| F["Consolidate qualified evidence across all three paths"]
    X["Authorized OSS2 findings and OSS3 capability requirements"] --> F
    F --> G{"Owner selects an eligible opportunity?"}
    G -->|No| H["Retain observed shortlist"]
    G -->|Yes| I["Plan a bounded reproduction baseline"]
```

### Scene 2: Prove the baseline and verify the candidate

Authorize baseline execution only after pre-CI requirements, an isolated runtime, resource budget and permission are established. Record base SHA, environment, fixture provenance, commands, expected and observed outcomes, and limits. An inconclusive baseline goes back to evidence review. Implementation requires its own authorization. Apply project-specific pre-CI before the existing independent Factory CI. After all required checks pass on the current head, PR Hygiene uses Skill Application reassessment and the approved environment pin for PR Description when that capability is available. Preserve upstream templates and policies.

```mermaid
flowchart TD
    A["Bounded baseline plan"] --> B{"Readiness and execution authorization established?"}
    B -->|No| C["Baseline pending"]
    B -->|Yes| D["Run baseline and retain evidence"]
    D --> E{"Behavior reproduced or capability gap demonstrated?"}
    E -->|No or inconclusive| F["Record outcome and reassess"]
    E -->|Yes| G{"Implementation authorized within WIP?"}
    G -->|No| H["Keep evidence for Owner review"]
    G -->|Yes| I["Implement and run upstream pre-CI"]
    I --> J{"Pre-CI passes?"}
    J -->|No| I
    J -->|Yes| K{"Independent CI passes on current head?"}
    K -->|No| I
    K -->|Yes| L["PR Hygiene reassesses via Skill Application"]
    L -->|Verified head changes| K
    L -->|Same verified head| M["Owner reviews the evidence and submission"]
```

### Scene 3: Submit, learn and promote

A human submits only after Owner authorization and upstream clearance. Maintainer-requested changes return through the applicable authorization, pre-CI and exact-head checks. Preserve submission and acceptance as separate public outcomes. Keep private findings in the authorized records. Route material shared improvements through EEP DEV, independent CI, QA observation and reviewed PROD pin promotion.

```mermaid
flowchart TD
    A{"Owner clears upstream submission?"} -->|Held| B["Keep artifact in private review"]
    A -->|Yes| C["Authorized human submits upstream"]
    C --> D{"Maintainer outcome"}
    D -->|Changes requested| E["Reassess authorization and repeat verification"]
    E --> A
    D -->|Accepted| F["Record external acceptance"]
    D -->|Declined or closed| G["Record upstream disposition"]
    F --> H["Capture transferable learning"]
    G --> H
    H --> I{"Shared change justified and authorized?"}
    I -->|No| J["Preserve finding in its owning record"]
    I -->|Yes| K["EEP DEV change and independent CI"]
    K --> L["Reviewed QA pin and observations"]
    L -->|Criteria unmet| K
    L -->|Criteria met and Owner approves| M["Reviewed PROD repin"]
```

## Existing controls

| Transition | Owning procedure |
| --- | --- |
| Intake and workspace | Use the existing onboarding and project EEP extension procedure. Genesis and Owner authorization govern access, the workspace, and disclosure. Record the versioned upstream policies and requirements. |
| Opportunity selection | Use [OSS Contribution Discovery](../06_AgentZone/skills/oss-contribution-discovery/SKILL.md) and the existing Owner decision route. |
| Candidate verification | Keep project-specific pre-CI evidence in the owning project and apply [Central CI](../00_UniversalStandards/15_Central_CI.md) on the exact head. |
| Description and review | Use [PR Hygiene](../06_AgentZone/skills/pr-hygiene/SKILL.md) and [Skill Application](../06_AgentZone/skills/skill-application/SKILL.md). Where PR Description is approved at the environment pin, invoke it after verification and before Owner review. |
| Learning and promotion | Use [CAPA Exception Handling](../06_AgentZone/skills/capa-exception-handling/SKILL.md) for qualifying failures, preserve [CAPA evidence](../docs/CAPA_EVIDENCE.md) in its owning record, and follow [DEV, QA and PROD promotion](01_Software_Factory.md#the-lifecycle-of-a-factory-capability). Keep private material in its authorized store. |

## Evidence-based scaling

Use one agreed measurement window and an Owner-approved envelope per proposed batch. Unknowns remain evidence gaps. The proposed Fibonacci sequence (1, 2, 3, 5, 8, 13, 21) is a portfolio planning model. Each expansion needs a separate readiness decision.

| Dimension | Measurement and evidence for expansion |
| --- | --- |
| Throughput | Count approved candidates, complete baselines, independently verified revisions and submissions by project and period. Report median elapsed time between stages and whether actual throughput supports the proposed batch under WIP. |
| CI capacity | Measure queue wait, job duration and runner minutes from CI history. Compare expected incremental demand with approved runner capacity and existing commitments. |
| Cost | Track compute minutes, artifact storage and attributable spend per verified candidate or batch. Compare actual and projected spend with the approved resource budget. |
| Governance | For every sampled progression, check authorization, current upstream policy, candidate SHA, required checks, evidence access and submission approval. Resolve material findings through the existing route before expanding affected work. |
| Operational reliability | Use complete, partial and failed acquisition and replay results with explicit denominators. Track digest match, reproducibility and recovery time. Require a complete reference baseline before calling the baseline operationally verified. |
| External validation | Track submissions and their pending, revision-requested, accepted or declined outcomes separately. Report acceptance rate for resolved submissions and time to maintainer decision. Require evidence for any acceptance claim and account for maintainer lead time in batch decisions. |

## Verification evidence and maturity

| Maturity | Evidence |
| --- | --- |
| Documented architecture | The baseline and project onboarding records support a reviewable design. |
| Implemented capability | Record each implemented component and its revision in its owning source. |
| Independently verified behavior | Keep acquisition, replay, reproduction and exact-head CI evidence in their owning records. The first reference baseline remains pending. |
| External validation | Upstream submission and maintainer acceptance are pending. Track each separately. |

### OSS Lab environment acceptance case

Apply the [shared environment standard](01_Software_Factory.md#shared-intelligence-and-workspace-routing)
to the existing Lab and Factory Orchestrator repositories and the current Specs bindings.

| Environment | Initial acceptance evidence |
| --- | --- |
| DEV | The host change uses the existing `bindOssLabHost` entry point. Record the internal PR, exact head and independent central CI before proposing a QA pin. |
| QA | Exercise that revision with the approved Lab bindings. Show restart recovery of the same session, denied unauthorized operations, exact-head signed CI verification and replay with one evidence record and one Jira outcome. An operational candidate must stop at Owner review. |
| PROD | Read back the approved revision and operating scope. Verify that the existing stakeholder states, handoffs and Owner-triggered reminder remain available with their original references. The documented manual Daily Report is the reporting continuity reference. A LangGraph contribution release requires separate QA evidence and an Owner-approved pin. |

Record the paths, assigned identities, pins, acceptance evidence and any missing capability
through existing Shared Intelligence and Specs records. Verify that agents routed through all
three workspace roots resolve the same approved standard via Skill Application. Documentation
approval establishes the standard; OSS Lab operational acceptance requires the evidence above.

### First validation case

The read-only pre-CI plan for [DuckDB #28082](https://github.com/duckdb/duckdb/issues/28082) is the first proposed validation case. The reference baseline must compare pinned versions on unchanged fixtures, record runtime memory separately from stored file size, and preserve results, errors, and environment provenance. Project-specific implementation, reproduction and upstream delivery require separate evidence. Documentation approval leaves the maturity classification at documented architecture pending operational validation.
