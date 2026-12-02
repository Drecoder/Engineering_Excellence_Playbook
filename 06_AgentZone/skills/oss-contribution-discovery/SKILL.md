---
name: oss-contribution-discovery
description: Qualify open-source contribution leads from scanner reports, CAPA findings, and Factory requirements for one Owner-reviewed shortlist.
---

# OSS Contribution Discovery

Use [Skill Application](../skill-application/SKILL.md) and the environment bindings for authorized DDI retrieval and repository relationships. Check the authoritative source for facts that are missing, stale, or disputed. Preserve CAPA findings and requirements in their owning records. Keep this work read-only.

| Path | Source and qualification |
| --- | --- |
| OSS1 — External | Read the existing deterministic scanner report and its snapshot. Retain eligibility and exclusion evidence. Mark incomplete retrieval explicitly. A ranking signal does not confirm a bug. |
| OSS2 — CAPA-driven | Read the existing finding, impact, and workaround. Link the original record. Treat an upstream cause as suspected unless linked evidence establishes it on a relevant revision. |
| OSS3 — Feature-driven | Link the Factory requirement, the upstream capability gap, and any existing implementation. Mark maintainer interest unknown unless there is linked maintainer evidence. |

For each lead, record the exact upstream repository, primary source links, relevant revisions, what was observed, uncertainties, and the next evidence check. Check the repository's current contribution policy and record its source, review date, assistance and disclosure limits, and status as permitted, conditional, discovery-only, prohibited, or unknown. Missing policy evidence leaves the status unknown.

Consolidate leads only when they refer to the same repository and evidence links them to the same upstream issue or narrowly defined change. Preserve all path labels and source references. Keep ambiguous matches separate and show any conflicting evidence. Use [the shortlist helper](scripts/shortlist.py) for deterministic grouping of normalized lead records. It performs no retrieval and does not infer relationships.

The helper reads a JSON list on stdin and writes grouped evidence on stdout. Each record needs `source_kind` (`scanner`, `capa`, or `requirement`) and `source_ref`. Supply `repository`, `opportunity_key`, and `relationship_ref` only when the relationship is established. Use `cause_evidence_ref` or `maintainer_ref` to support confirmed status, and `policy.source_ref` and `policy.reviewed_on` to support policy status. Report leads without source references as evidence gaps rather than passing them into the helper.

Return one shortlist in the existing daily report, with evidence gaps and policy restrictions visible. The Owner selects work when the one-contribution slot is available. Discovery neither authorizes implementation nor changes records, the scanner, schedules, or CI.
