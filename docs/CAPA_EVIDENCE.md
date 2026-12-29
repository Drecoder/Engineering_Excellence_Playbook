# CAPA evidence history

## 2026-11-29: F-0042 — Toolchain and plan results

- PR: <https://github.com/Drecoder/Genesis/pull/7>
- Revision: 0d05151fe68fcbf9867abdcda127794239ff9e08
- CI: <https://github.com/Drecoder/Genesis/actions/runs/46352986593>
- Observation: Pinned OpenTofu setup ran. HCL validation still reported unsupported governance inputs, and Terratest still failed on required topology plans and GCP credentials. These failures are distinct from the earlier missing-tool failure.

## 2026-11-29: F-0043 — Candidate scan

- PR: <https://github.com/Drecoder/Genesis/pull/7>
- Revision: 0d05151fe68fcbf9867abdcda127794239ff9e08
- CI: <https://github.com/Drecoder/Genesis/actions/runs/46352986593/job/141630501642>
- Observation: Trivy still failed on the existing go-getter and gRPC critical findings.

## 2026-11-29: F-0043 — Go-getter update

- PR: <https://github.com/Drecoder/Genesis/pull/10>
- Revision: 9025b21472bf1d23792993e08c9d35058d0c6366
- CI: <https://github.com/Drecoder/Genesis/actions/runs/45515222727>
- Observation: Trivy passed on the go-getter update. The aggregate Gates verdict failed.

## 2026-11-29: F-0043 — gRPC update

- PR: <https://github.com/Drecoder/Genesis/pull/13>
- Revision: be88f854ba187cb338631d9383abc43a4c0f7b3a
- CI: <https://github.com/Drecoder/Genesis/actions/runs/45515241090>
- Observation: Trivy and the aggregate Gates verdict failed on the gRPC update. The combined upgrades remain unverified.

## 2026-12-01: F-0100 — Inference unit destroyed; no template on the runner identity

- PR: <https://github.com/Drecoder/sovereign-vpc-gcp/pull/78>
- Revision: bcebc90add9771780d49563c96ae54c68f7a6ea6
- CI: <https://github.com/Drecoder/sovereign-vpc-gcp/actions/runs/46714146881/job/142890015987>
- Observation: The PR's Plan (dev) ran SEC-014 on every unit and allow-listed the inference template's replacement onto ollama-inference. The owner then destroyed live/dev/gcp/inference from main at f25dc8e, using a reviewed saved plan (0 to add, 0 to change, 5 to destroy). Afterwards the ollama-* instance-template list and the ollama-inference managed-group list returned nothing. sovereign-vpc-gcp #80 removes the unit from code.

## 2026-12-02: F-0028 — Genesis delivery merged

- PR: <https://github.com/Drecoder/Genesis/pull/20>
- Revision: 6d54a2fe2183614645cf973f0cf4aec203e12d54
- CI: <https://github.com/Drecoder/Genesis/actions/runs/46959672719>
- Observation: Every applicable mandatory gate passed on the exact head: secret scanning, SAST (Semgrep) with Go rules, HCL gates with SEC-*, Trivy (no critical or KEV finding), Go vet, build, tests and govulncheck (0 findings), Features Map and Gates verdict. The shared gates are pinned to the full SHA d1857be (F-0028); main's `.github/workflows` holds only `gates.yml` and `agent-pr-caller.yml`, so no repository plan or apply workflow remains (F-0040, F-0056); go-getter 1.8.6 and gRPC 1.83.2 cleared the critical CVEs (F-0043). Plans are credential-free configuration evidence; nothing was applied. Related PRs: Genesis #7 and #19. merged as 7372e70f6c620edd0dba9f36d666239264780a1d; main's tree 07aee87 equals the head's.

## 2026-12-02: F-0040 — Genesis delivery merged

- PR: <https://github.com/Drecoder/Genesis/pull/20>
- Revision: 6d54a2fe2183614645cf973f0cf4aec203e12d54
- CI: <https://github.com/Drecoder/Genesis/actions/runs/46959672719>
- Observation: Every applicable mandatory gate passed on the exact head: secret scanning, SAST (Semgrep) with Go rules, HCL gates with SEC-*, Trivy (no critical or KEV finding), Go vet, build, tests and govulncheck (0 findings), Features Map and Gates verdict. The shared gates are pinned to the full SHA d1857be (F-0028); main's `.github/workflows` holds only `gates.yml` and `agent-pr-caller.yml`, so no repository plan or apply workflow remains (F-0040, F-0056); go-getter 1.8.6 and gRPC 1.83.2 cleared the critical CVEs (F-0043). Plans are credential-free configuration evidence; nothing was applied. Related PRs: Genesis #7 and #19. merged as 7372e70f6c620edd0dba9f36d666239264780a1d; main's tree 07aee87 equals the head's.

## 2026-12-02: F-0043 — Genesis delivery merged

- PR: <https://github.com/Drecoder/Genesis/pull/20>
- Revision: 6d54a2fe2183614645cf973f0cf4aec203e12d54
- CI: <https://github.com/Drecoder/Genesis/actions/runs/46959672719>
- Observation: Every applicable mandatory gate passed on the exact head: secret scanning, SAST (Semgrep) with Go rules, HCL gates with SEC-*, Trivy (no critical or KEV finding), Go vet, build, tests and govulncheck (0 findings), Features Map and Gates verdict. The shared gates are pinned to the full SHA d1857be (F-0028); main's `.github/workflows` holds only `gates.yml` and `agent-pr-caller.yml`, so no repository plan or apply workflow remains (F-0040, F-0056); go-getter 1.8.6 and gRPC 1.83.2 cleared the critical CVEs (F-0043). Plans are credential-free configuration evidence; nothing was applied. Related PRs: Genesis #7 and #19. merged as 7372e70f6c620edd0dba9f36d666239264780a1d; main's tree 07aee87 equals the head's.

## 2026-12-02: F-0056 — Genesis delivery merged

- PR: <https://github.com/Drecoder/Genesis/pull/20>
- Revision: 6d54a2fe2183614645cf973f0cf4aec203e12d54
- CI: <https://github.com/Drecoder/Genesis/actions/runs/46959672719>
- Observation: Every applicable mandatory gate passed on the exact head: secret scanning, SAST (Semgrep) with Go rules, HCL gates with SEC-*, Trivy (no critical or KEV finding), Go vet, build, tests and govulncheck (0 findings), Features Map and Gates verdict. The shared gates are pinned to the full SHA d1857be (F-0028); main's `.github/workflows` holds only `gates.yml` and `agent-pr-caller.yml`, so no repository plan or apply workflow remains (F-0040, F-0056); go-getter 1.8.6 and gRPC 1.83.2 cleared the critical CVEs (F-0043). Plans are credential-free configuration evidence; nothing was applied. Related PRs: Genesis #7 and #19. merged as 7372e70f6c620edd0dba9f36d666239264780a1d; main's tree 07aee87 equals the head's.

## 2026-12-02: F-0123 — Genesis SAST half

- PR: <https://github.com/Drecoder/sovereign-vpc-gcp/pull/82>
- Revision: 5a56b7e1f6ab94821da3e5692c2a24a4e691c42c
- CI: <https://github.com/Drecoder/sovereign-vpc-gcp/actions/runs/46953901203/job/143722637404>
- Observation: SAST now runs on Go repositories and the verdict requires it, so Genesis's required SAST check no longer passes by skipping. Still open: the Genesis ruleset does not yet require `Gates verdict` (owner action, KAN-129). <https://github.com/Drecoder/sovereign-vpc-gcp/actions/runs/46953901203/job/143722637404> (self-test: a seeded Go flaw is blocked by Go rules; clean Go passes); <https://github.com/Drecoder/Genesis/actions/runs/46959672719/job/143744090440> (Genesis SAST ran with Go rules, 0 findings) <https://github.com/Drecoder/sovereign-vpc-gcp/pull/82> (merged as d1857bef8b029281b4e5d5dc91792a5eb8deaafa), repinned by <https://github.com/Drecoder/Genesis/pull/20>

## 2026-12-02: F-0152 — Acceptance tests aligned with approved scope

- PR: <https://github.com/Drecoder/Genesis/pull/20>
- Revision: 6d54a2fe2183614645cf973f0cf4aec203e12d54
- CI: <https://github.com/Drecoder/Genesis/actions/runs/46959672719/job/143744090510>
- Observation: The three empty `apps/gcp` scaffolds and their test were removed after a consumer check, and the acceptance tests now cover only built modules (AWS networking and compute, GCP compute); all passed. The factory-wide rule landed in EEP #153 (5bf118f). KAN-149.

## 2026-12-07: F-0034 — Plan pool scaled up from zero and back to zero

- PR: <https://github.com/Drecoder/sovereign-vpc-gcp/pull/83>
- Revision: 7619566fb60db43baf34e90bbadcde135ecbafe6
- CI: <https://github.com/Drecoder/sovereign-vpc-gcp/actions/runs/47768495883/job/146459082464>
- Observation: With the plan pool at 0, #83's jobs queued at 07:01:39Z; runner-scaler run 47768501224 (07:01:57Z) logged current 0, queued 2, target 2; the jobs ran on ephemeral runners ci-runner-plan-0fd0-45f70d (07:03:08–07:17:23Z) and ci-runner-plan-t6j9-9ba252 (07:03:56–07:15:57Z) and passed; run 47770462443 (07:16Z) held target 2 while a job ran; run 47770978817 (07:20:28Z) set target 0 after the last job ended at 07:20:07Z; run 47771445907 (07:23Z) showed current 0. This meets F-0034's recorded verification for the plan pool. Not closed: KAN-119 still needs the designed-to-fail queued-age alert run (F-0084) and the F-0091, F-0052 and F-0086 proofs, and the scaler's log lines carry no trace_id. <https://github.com/Drecoder/sovereign-vpc-gcp/actions/runs/47768501224> <https://github.com/Drecoder/sovereign-vpc-gcp/actions/runs/47770978817> <https://github.com/Drecoder/sovereign-vpc-gcp/actions/runs/47771445907> (KAN-119, owner decision 11)

## 2026-12-07: F-0022 — Jira ticket parsing contract tests pass in CI

- PR: <https://github.com/Drecoder/factory-orchestrator/pull/10>
- Revision: 2e1c24e088077f784889568e57fc8a5a02696b69
- CI: <https://github.com/Drecoder/factory-orchestrator/actions/runs/45430709389/job/138575048894>
- Observation: The Jira adapter's parsing contract tests (`test/contract/jira-ticket.test.ts`) were committed failing in fb99ad6, then passed with the parser in 2e1c24e. They include KAN-59's real body (`test/contract/fixtures/KAN-59.description.md`) as the valid case. The TypeScript gates and the Gates verdict passed on that head (verdict job 138601257090). This meets F-0022's recorded verification ("pending until the adapter and its tests exist"); the register row is unchanged, and closure is the owner's (KAN-14).

## 2026-12-07: F-0021 — Fence contract test passes against the real fence

- PR: <https://github.com/Drecoder/factory-orchestrator/pull/3>
- Revision: d1c6a55069d44e1ada082be68911c22c10430680
- CI: <https://github.com/Drecoder/factory-orchestrator/actions/runs/42685403961/job/129390833602>
- Observation: The item 9 contract test (8008cc9: a lease held with T2/O refuses a write carrying T1/O) passed in the TypeScript gates against the real fence. Not shown by this run: the test failing against the owner-only mutant, and KAN-58's fixture failing on a surviving mutant. Both halves of F-0021's verification stay open, and the row is unchanged (KAN-14).

## 2026-12-07: F-0159 — #20 passes the CRAP gate under QP-021 policy 2.3.0

- PR: <https://github.com/Drecoder/factory-orchestrator/pull/20>
- Revision: b4210870deff81278103af30c7881d346bde6b47
- CI: <https://github.com/Drecoder/factory-orchestrator/actions/runs/47769938066/job/146463793282>
- Observation: On head b421087 the CRAP job reported "Policy Engine policy-engine-reference 2.3.0", Decision PASS. Neither tests nor thresholds were changed after EEP #173 (2f264cb) ratcheted detection instead of the ratio. #20 merged as 260d60a. The other half of F-0159's verification ("both vectors pass ... in the policy-engine service") is not established here, and the row is unchanged (KAN-14).

## 2026-12-08: F-0042 — Genesis's quality file merged with every applicable gate green

- PR: <https://github.com/Drecoder/Genesis/pull/28>
- Revision: 03580a9056d51ddb4880ffe45466e4a227d1308b
- CI: <https://github.com/Drecoder/Genesis/actions/runs/47990257920/job/147222846541>
- Observation: Genesis #28 (merged as 5a160bb) added .ci/quality.v1.json, valid against quality.v1, with Gates verdict, Go and HCL gates green; OpenTofu and the image declaration were already resolved on main (#20, #27), so all three of F-0042's items are met, and the row is unchanged pending the owner's closure (KAN-71); the Go stack does not yet measure coverage against the declared floor (KAN-71 comment 10322).

## 2026-12-08: F-0021 — The owner-only fence mutant is killed in independent CI

- PR: <https://github.com/Drecoder/factory-orchestrator/pull/24>
- Revision: 2d7acf3afcf1f4de29690ba8139bcf095052e773
- CI: <https://github.com/Drecoder/factory-orchestrator/actions/runs/47989730640/job/147218842143>
- Observation: A designed-to-fail PR (closed unmerged) dropped the token check from the four owner-paired lease conditions (orchestrator.ts 227, 374, 390, 419); TypeScript gates failed with 5 of 218 tests red: the four T1/T2-same-owner fence contract tests (KAN-14 item 9) and acceptance test 12, which shows verification half (a), and the row is unchanged (KAN-14).

## 2026-12-08: F-0021 — The central mutation gate's fixture fails on a surviving mutant

- PR: <https://github.com/Drecoder/sovereign-vpc-gcp/pull/85>
- Revision: 1bfa113e1fa3b8db075b38254e7392d36dc1e308
- CI: <https://github.com/Drecoder/sovereign-vpc-gcp/actions/runs/47853312868/job/146747458648>
- Observation: The gates self-test ran tests/gates/mutation/cases.sh against the real gate and reported "ok: survivors below an 80% floor fail" (KAN-58's fixture), which shows verification half (b); with (a), both halves of F-0021's recorded verification are shown, and the row is unchanged pending the owner's closure (KAN-14).

## 2026-12-08: F-0038 — The six repositories it names hold the four rule types on main

- PR: <https://github.com/Drecoder/Engineering_Excellence_Playbook/pull/181>
- Revision: 9bd05a15a26b5b9e38c198ad49e05bc044e7c2d2
- CI: <https://github.com/Drecoder/Engineering_Excellence_Playbook/actions/runs/47886908636/job/146866324260>
- Observation: EEP #181's reassessment (merged as b0db97d) read GET /repos/Drecoder/{repo}/rules/branches/main for sovereign-vpc-gcp, aws-builder-agent, agent-notepad, compliance-authority, coqui-tts and gcp-reviewer-agent: each returns deletion, non_fast_forward, pull_request and required_status_checks, which is F-0038's recorded verification; re-read on 2026-12-08 with the same result; code-owner review, the scheduled check, F-0057 and F-0123 stay open (KAN-129).

## 2026-12-08: F-0012 — The CI project is inside the organization, and the parent check runs green

- PR: <https://github.com/Drecoder/sovereign-vpc-gcp/pull/93>
- Revision: af45914860900d715d27e0b00d4ed79d6da3aae7
- CI: <https://github.com/Drecoder/Genesis/actions/runs/48199471621>
- Observation: Genesis project-parents, authenticated through the genesis-observer provider (sovereign #89, #92, #93 applied by the owner on 2026-12-08), listed the billing account's projects and logged {"finding":"F-0012","projects":2,"status":"pass","violations":null}; the owner's gcloud read sovereign-vpc-488522's parent as organization 459458052777 the same day. The first dispatch (run 48194305252) failed on the disabled Cloud Billing API, fixed by #93.

## 2026-12-14: F-0219 — A cloud agent session retrieved and verified a published Relay snapshot without a manual download

- PR: <https://github.com/Drecoder/stakeholder-relay/pull/15>
- Revision: 8a001f45ed1f91f38c764c4d384a7e2a73722c6c
- CI: <https://github.com/Drecoder/stakeholder-relay/actions/runs/49389449305>
- Observation: Run 49389449305 (workflow_dispatch on main 8a001f4, owner-approved 20:49Z) succeeded: acquire (read-only) then publish, which published release snapshot-49389449305-1 at 20:50:05Z, tag commit 8a001f4, after its own consumer check. A Claude Code cloud session then fetched both assets over the REST release-asset route (GET /repos/Drecoder/stakeholder-relay/releases/assets/{id}, served through the allowlisted GitHub hosts, no new network permission) with SHA-256 matching GitHub's recorded asset digests: manifest.json d5a843fe…b934, snapshot-49389449305-1.tar.gz 36cb2462…6b28. `snapshot_release.py verify` taken from main at 8a001f4 accepted them at 20:50:45Z (4 files; tag, run, source repository and tag commit consistent; generated_at 20:49:47Z inside the 26 h window; coverage fastapi/fastapi complete, equal to the ranked configuration on main, which an unscoped dispatch acquires). On the same assets it refused a tampered bundle (bundle_digest_mismatch), a wrong tag commit (tag_commit_mismatch), a 3.6 s freshness window (stale) and the full 18-repository portfolio (expected_repository_missing); no credential pattern appears in the extracted files. `gh release download` itself was refused in the session because it uses GraphQL; the REST route served the same bytes.

## 2026-12-26: F-0231 — The Builder's logs reach a collector with their trace ID

- PR: <https://github.com/Drecoder/aws-builder-agent/pull/51>
- Revision: 3e87f9bfffa3730ac25b596814ae3dc21b1c29e6
- CI: <https://github.com/Drecoder/aws-builder-agent/actions/runs/51836444766>
- Observation: The run's TypeScript gate passed with test/telemetry-export.e2e.test.ts included. The test requires the log line to reach a local OTLP collector with the trace's ID, and fails when the loader hook is removed. An agent re-ran the test on the merged main (3b60037) on 2026-12-26 and it passed.

## 2026-12-26: F-0231 — The Reviewer's logs reach a collector with their trace ID

- PR: <https://github.com/Drecoder/gcp-reviewer-agent/pull/17>
- Revision: db7bf366a7bff3305fd316daaf12610f312c595f
- CI: <https://github.com/Drecoder/gcp-reviewer-agent/actions/runs/51837897760>
- Observation: The run's TypeScript gate passed with test/telemetry-export.e2e.test.ts included. The test requires the log line to reach a local OTLP collector with the trace's ID, and fails when the loader hook is removed. An agent re-ran the test on the merged main (a796b9e) on 2026-12-26 and it passed.

## 2026-12-26: F-0232 — A Builder run that ends normally delivers its telemetry

- PR: <https://github.com/Drecoder/aws-builder-agent/pull/51>
- Revision: 3e87f9bfffa3730ac25b596814ae3dc21b1c29e6
- CI: <https://github.com/Drecoder/aws-builder-agent/actions/runs/51836444766>
- Observation: The run's TypeScript gate passed with test/telemetry-export.e2e.test.ts included. The test lets the run end normally and requires its log line, trace and metrics at a local OTLP collector, and fails when the flush is removed. An agent re-ran the test on the merged main (3b60037) on 2026-12-26 and it passed.

## 2026-12-26: F-0232 — A Reviewer run that ends normally delivers its telemetry

- PR: <https://github.com/Drecoder/gcp-reviewer-agent/pull/17>
- Revision: db7bf366a7bff3305fd316daaf12610f312c595f
- CI: <https://github.com/Drecoder/gcp-reviewer-agent/actions/runs/51837897760>
- Observation: The run's TypeScript gate passed with test/telemetry-export.e2e.test.ts included. The test lets the run end normally and requires its log line, trace and metrics at a local OTLP collector, and fails when the flush is removed. An agent re-ran the test on the merged main (a796b9e) on 2026-12-26 and it passed.

## 2026-12-26: F-0233 — A failed Builder run keeps its exit code when a signal arrives during the flush

- PR: <https://github.com/Drecoder/aws-builder-agent/pull/52>
- Revision: 4ee8b2a1bbcafde348f3a7e9795b79de6e314d32
- CI: <https://github.com/Drecoder/aws-builder-agent/actions/runs/51837908993>
- Observation: The run's TypeScript gate passed with test/bootstrap.test.ts included. The test sends a signal while a failed run is flushing and requires its exit code to be kept, and fails with the old handler. A live run with SIGTERM during the flush kept exit code 3; the old handler gave 0. An agent re-ran the test on the merged main (3b60037) on 2026-12-26 and it passed.

## 2026-12-26: F-0236 — The notepad sends nothing to an endpoint it refused

- PR: <https://github.com/Drecoder/agent-notepad/pull/27>
- Revision: 4c1b59cb9259026858270f0c45190e42e526a205
- CI: <https://github.com/Drecoder/agent-notepad/actions/runs/52007799653>
- Observation: The run's TypeScript gate passed with test/bootstrap.test.ts included. The test runs the real start-up file with a refused plaintext endpoint and requires that no trace, metric or log reaches a local listener. An agent ran the new tests against the earlier source: 4 failed, and the listener received traces and metrics. The merge commit de5a829 has the same content as the tested revision.

## 2026-12-29: F-0241 — The CRAP gate decides a top-of-file deletion and a renamed module

- PR: <https://github.com/Drecoder/sovereign-vpc-gcp/pull/109>
- Revision: a8d709ce7b021d338a46166a8a6bbcd5905face6
- CI: <https://github.com/Drecoder/sovereign-vpc-gcp/actions/runs/52255437831>
- Observation: The run's gate self-test passed with both new cases included. Each case sends one of the two changes through the real gate and requires a PASS decision without QP-001. An agent ran the same cases against the earlier gate (50e0d37) locally, with a stand-in for docker: both blocked with QP-001. The revision merged as ea61482.

## 2026-12-29: F-0243 — The Builder refuses look-alike hosts and plaintext endpoints for one signal

- PR: <https://github.com/Drecoder/aws-builder-agent/pull/53>
- Revision: 157b590d1f6c1c8fffbfc7de9c2fdee1a30aad2c
- CI: <https://github.com/Drecoder/aws-builder-agent/actions/runs/52193527921>
- Observation: The run's TypeScript gate passed with test/export-policy.test.ts and test/bootstrap.test.ts included. The tests require a refusal for a remote host that contains "localhost" and for a plaintext endpoint set for a single signal. An agent ran the new tests against the earlier source and they failed. The merge commit 48b0c93 has the same content as the tested revision.

## 2026-12-29: F-0243 — The Reviewer refuses look-alike hosts and plaintext endpoints for one signal

- PR: <https://github.com/Drecoder/gcp-reviewer-agent/pull/19>
- Revision: e56de7dd424f190ab2963656ed38c8ead4578665
- CI: <https://github.com/Drecoder/gcp-reviewer-agent/actions/runs/52193528032>
- Observation: The run's TypeScript gate passed with test/export-policy.test.ts and test/bootstrap.test.ts included. The tests require a refusal for a remote host that contains "localhost" and for a plaintext endpoint set for a single signal. An agent ran the new tests against the earlier source and they failed. The merge commit 115466d has the same content as the tested revision.

## 2026-12-29: F-0243 — The compliance authority refuses look-alike hosts and plaintext endpoints for one signal

- PR: <https://github.com/Drecoder/compliance-authority/pull/29>
- Revision: 10209e53b726eb846589d9a41245f58dc406ff46
- CI: <https://github.com/Drecoder/compliance-authority/actions/runs/52365509084>
- Observation: The run's Python gates and image tests passed with tests/test_service_and_telemetry.py included. The tests require a refusal for a remote host that contains "localhost" and for a plaintext endpoint set for a single signal. An agent ran the new tests against the earlier source and they failed. The merge commit e358eee has the same content as the tested revision.

## 2026-12-29: F-0243 — The narration job refuses look-alike hosts and plaintext endpoints for one signal

- PR: <https://github.com/Drecoder/coqui-tts/pull/28>
- Revision: 5949985bfaa6ac9f5c21109010d6bbfe9f89c8cd
- CI: <https://github.com/Drecoder/coqui-tts/actions/runs/52365520615>
- Observation: The run's Python gates and image tests passed with tests/test_telemetry.py included. The tests require a refusal for a remote host that contains "localhost" and for a plaintext endpoint set for a single signal. An agent ran the new tests against the earlier source and they failed. The merge commit 615609b has the same content as the tested revision.

## 2026-12-29: F-0245 — The CRAP gate measures a tested source file that declares no function

- PR: <https://github.com/Drecoder/sovereign-vpc-gcp/pull/115>
- Revision: e5421294b4c80b3e064e49ccc1a3f000ed2d2933
- CI: <https://github.com/Drecoder/sovereign-vpc-gcp/actions/runs/52590873136>
- Observation: The run's gate self-test passed with the new cases included. A tested file without functions goes through the real gate and must get a PASS decision without QP-005; an untested one must block with QP-005. An agent ran the same cases against the earlier gate (6491042) locally in the pinned image: the tested file blocked with QP-005. The revision merged as 42c3d56.
