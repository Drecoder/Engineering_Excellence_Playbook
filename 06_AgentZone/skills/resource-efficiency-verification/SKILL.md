---
name: resource-efficiency-verification
description: Verify resource lifecycle and execution efficiency during applicable event-driven testing using existing deterministic telemetry. Route observed anomalies through existing CAPA.
---

# Resource Efficiency and Lifecycle Verification

Apply to every applicable engineering test event under [Central CI](../../../00_UniversalStandards/15_Central_CI.md#event-driven-verification). Use the existing job lifecycle, Test Quality, Concurrency Governors, Observability Rules, [Cost](../../../03_InfrastructureZone/05_Cost.md) and USE metrics. Routine verification is deterministic; an agent investigates anomalies, on demand, through CAPA. This skill creates no scheduler, separate runner, telemetry service, quality exception or new authority.

## Inspect, execute and reconcile

1. **Before execution:** record the required repository, exact revision, verification inputs, workload, runner/toolchain identity, relevant resource baseline and existing limits. Resolve whether the event requires fresh verification or permits valid prior evidence under Test Quality. Retain mandatory independent gates. Inspect only resources within the workload's authorized boundary.
2. **During execution:** collect the existing lightweight workload telemetry, where applicable and available. Prefer runner/job timings, process and PID observations, CPU time, peak memory, disk low-point and storage usage, container lifecycle and existing network-transfer counters. Use the existing CI collectors. An additional probe needs a workload-specific reason, a measured overhead and the approved change route. Preserve test outcomes and failure semantics.
3. **After execution:** reconcile resource use against comparable workload evidence and applicable limits. On success, failure or cancellation, inspect the resources created by the workload and verify expected cleanup, including child processes, containers, temporary files and intended ephemeral resources. Keep intended evidence artifacts according to existing retention rules. Record actual job duration and outcome, relevant peaks or deltas, cleanup evidence and any unavailable measurements in the existing CI evidence and throughput record.

| Control | Applicable evidence |
| --- | --- |
| Process and PID lifecycle | Child exit/reaping, orphan/zombie observations, PID capacity/peak or launch failure |
| CPU and memory | Existing CPU/wall time, peak resident memory or workload-specific leak evidence |
| Containers and storage | Expected termination, created-resource cleanup, disk low-point and retained artifacts |
| Network | Available transfer/request metrics and repeated transfers against unchanged inputs |
| Execution, runners and cost | Comparable exact-input job/attempt identities, elapsed runner minutes, retries, superseded runs and actual billed cost when available |

## Disposition

- Normal supported measurements and cleanup evidence are persisted through the existing outcome and handoff. Missing measurements remain explicit; use the existing failure rules when required evidence is unavailable.
- A verified anomaly invokes [CAPA Exception Handling](../capa-exception-handling/SKILL.md) and PR Hygiene at the existing failure boundary. Distinguish candidate, baseline, runner and environment failure; reproduce the cause and verify the smallest correction. Resource launch errors and incomplete verification cannot count as successful tests or killed mutants. Avoid blind retries. An agent is called for materially anomalous evidence, never scheduled to look for anomalies.
- Set or adjust thresholds only from measured comparable workloads under the existing approval route. Do not relax limits, sampling, thresholds, mutation counts, coverage or independent verification to obtain a passing outcome. Report measured, projected and independently verified efficiency separately.

## Initial regression — F-0115 / KAN-116

The public harness mutation shard repeatedly encountered `BlockingIOError` during subprocess launch. In the pinned image, a constrained process fixture reproduced orphaned zombie accumulation and the resource failure. The exact same real shard-zero subset retained 29 zombies without an init reaper; the corrected invocation completed with zero zombies and exposed a surviving mutant. Verify the actual container wrapper's orphan reaping before the expensive independent mutation shards. The controlled PID limit is a test fixture, not a production runner setting. Preserve the complete mutation population and require independently verified corrected results through the existing CAPA closure procedure.
