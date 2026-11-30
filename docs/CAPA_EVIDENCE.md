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
