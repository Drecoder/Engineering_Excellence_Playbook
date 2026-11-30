# CAPA evidence follow-up

Pending canonical journal reconciliation. The current journal requires one register row per dated entry and seals existing entries.

## 2026-11-29: Evidence follow-up for Genesis HCL, Terratest, and dependency gates

- **Related findings:** F-0041, F-0042, F-0043, F-0057, F-0122. Existing correction work is tracked under KAN-71, KAN-72, KAN-73, KAN-74, KAN-76, and KAN-129.
- **HCL:** Format and lint passed on the earlier run. Module validation exposed a distinct parent/child contract mismatch. Wiring the AWS region input and policy-ID output removed one unsupported argument. The remaining contract failures are open. They do not establish closure of the earlier GCP governance findings.
- **Terratest:** The pinned OpenTofu setup now passes. Correcting provider-specific fixture inputs exposed empty topology plans in the required cases. The GCP compute plan also lacks a verified CI identity. Fix the actual AWS/GCP implementations and confirm the GCP plan identity and app fixtures before changing those cases. The approved matrix keeps AWS/GCP topology mandatory and retains applicable static checks for Azure.
- **Dependencies:** The same two critical test dependencies still block PR #7. Existing Dependabot PRs #10 and #13 carry the updates. Trivy passed on #10 alone and failed on #13. Both aggregate verdicts failed. Verify the combined dependencies through the existing review route. The update PRs provide new evidence for F-0057, whose settings verification remains separate.
- **Independent evidence:** Genesis #7 at 0d05151, Actions run 46352986593. HCL, Terratest, Trivy, and the overall verdict failed. Dependabot runs 45515222727 and 45515241090 provide the individual scan evidence.
- **Status:** Open. Evidence follow-up only. The newly observed contract and topology failures remain actionable under the existing implementation tickets. Reconcile distinct CAPA intake and its projection before closure.
