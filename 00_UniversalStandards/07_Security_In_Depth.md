# Security in Depth

*No single control is trusted to hold. Every layer assumes the one before it can fail.*

This is the central security standard for every project that follows the playbook. Detailed
guidance lives in `03_InfrastructureZone/02_Security_IAM_Policies.md` (identity and access) and
`05_Metadata/Least_Privilege_Checklist.md`. The enforceable subset is in `AGENTS.md` →
**Security Rules**. The guardrails the cloud control plane enforces underneath all of this (org
policies, SCPs) are in `08_Governance_Guardrails.md`.

---

## 1️⃣ The Layers

| # | Layer | Protects | Core controls |
| :--- | :--- | :--- | :--- |
| 1 | **Human authentication** | Who a person is | SSO with MFA everywhere |
| 2 | **Human authorization** | What a person can do | Roles per environment, required approvals |
| 3 | **Workload and agent identity** | Who a service or agent is | Short-lived federated credentials |
| 4 | **Workload and agent authorization** | What a service or agent can do | Least privilege, allow-listed tools |
| 5 | **Data in transit** | Data moving between systems | TLS everywhere, authenticated service-to-service traffic |
| 6 | **Data at rest** | Stored data | Encryption with managed keys, no public access |
| 7 | **Data in model context** | Data sent to models | No secrets in prompts, logs, or spans |
| 8 | **Detection and audit** | Knowing a layer failed | Central audit logs and alerts |

---

## 2️⃣ Human Authentication

- **SSO with MFA** for source control, cloud consoles, observability, and notification channels.
  Phishing-resistant MFA (security keys / passkeys) for anyone with prod or admin access.
- **No shared accounts.** Every action traces to one named person.
- **No long-lived personal cloud credentials.** People reach clouds through SSO-issued, short-lived
  sessions.
- Offboarding removes access in one place (the identity provider), not in each tool.

### Session lifetimes

Two timers, set separately. The sign-in session decides how often a person re-authenticates. The
cloud credential lifetime decides how long stolen credentials stay usable. The SDKs refresh cloud
credentials from a valid sign-in session automatically, so a short credential lifetime never
interrupts work.

| Timer | Everyone (NIST SP 800-63B-4 AAL2) | Prod or admin access (AAL3) |
| :--- | :--- | :--- |
| Sign-in session: re-authenticate at least every | 24 hours (platform default: 8 hours) | 12 hours |
| Sign-in session: inactivity timeout, where the IdP supports it | 1 hour | 15 minutes |
| Cloud credentials (AWS permission set, GCP token, Azure token) | 1 hour | 1 hour |

- **1 hour is the default and the ceiling for cloud credentials.** A longer lifetime (AWS allows up
  to 12 hours) needs a reviewed exception with an owner and an expiry, like any other exception.
- The 8-hour sign-in session is one MFA login per working day. Teams may set it shorter, never
  longer than the column above allows.
- AAL3 requires phishing-resistant MFA (security keys or passkeys), which this section already
  requires for prod and admin access.

---

## 3️⃣ Human Authorization

- Access is granted by **role and environment**, never individually where a group will do.
- **Branch protection** on every default branch: required reviews, required status checks, no
  force-push. Merges to staging and prod require human approval.
- **The merge is the gate.** Human approval is enforced by the forge on the merge itself (protected
  branches with required reviewers and checks, no bypass — admins included). A deploy that runs
  automatically after an approved merge is fine; a manual deploy button without merge approval
  does not satisfy this rule.
- **Separation of duties:** the person who writes a change is not its only approver for prod.
- **Break-glass access** is time-limited, requires a reason, alerts on use, and is reviewed in
  the post-mortem.
- Access is reviewed periodically; unused roles are removed.

---

## 4️⃣ Workload and Agent Identity

- CI, agents, and services authenticate with **federated, short-lived credentials** (GitHub OIDC,
  AWS IAM roles, GCP Workload Identity Federation). **No static keys.**
- **Workload credentials live 1 hour at most**, the cloud default (AWS STS role sessions, GCP
  service account tokens). They are never extended: on GCP,
  `iam.allowServiceAccountCredentialLifetimeExtension` stays unset, and a job that runs longer
  re-exchanges its OIDC token instead.
- Trust policies pin the token's subject to the exact repository, branch, and environment.
- **Separate identities per purpose:** a read-only plan identity and a post-merge apply identity;
  one identity per Deployment Unit per environment.

---

## 5️⃣ Workload and Agent Authorization

- **Least privilege** at the lowest resource level; no basic/admin roles on workloads; permissions
  boundaries (AWS) and org policies (GCP) as ceilings.
- Agents are limited by their **tool allow-list** and sandbox; they never apply infrastructure and
  never write outside their sandbox (`06_AgentZone/01_Agent_Standards.md`).
- Deployment Units never read each other's state; they share values only through outputs.
- **CI pipelines are workloads too.** Every workflow declares `permissions:` with read-only
  defaults (`contents: read`) and grants more per job, only where that job needs it (e.g.
  `id-token: write` for the plan or apply job alone).
- **Shared CI is shared code, not shared identity.** Reusable workflows live once in a central
  repo, and its Actions access is set to the narrowest scope that reaches its callers: the owning
  user or organization, never public. Prefer a dedicated repo that holds only shared workflows, so
  granting access exposes nothing else. Callers pass secrets explicitly, never `secrets: inherit`,
  and cloud trust policies keep pinning the caller repo, so calling a shared workflow never grants
  its home repo's identities.
- Callers pin shared workflows to a full commit SHA, never a tag or a branch. How the shared
  gate workflow is built, called, and changed is `15_Central_CI.md`.
- **Workflow files are code and are checked like code.** actionlint and zizmor find the workflow
  anti-patterns (`AP-GHA-*` in `schemas/antipatterns.v1.json`): untrusted input expanded into a
  script, actions not pinned to a commit SHA, broad job permissions, `pull_request_target`,
  persisted checkout credentials, and `secrets: inherit`.

### If an agent's environment is read

Isolation and blocked inbound connections make a read less likely. They do not decide what a reader
finds. So design each environment where an agent or agent-written code runs (a hosted session, a
sandbox, a CI job) around one question: **which of its credentials would still work after it is
read?** The whole environment counts, not only the agent's own process: files, environment variables,
session history, caches and any identity endpoint it can reach.

| Credential | Still works after a read? | Rule |
| :--- | :--- | :--- |
| Static key, personal access token, private key file | Until someone rotates it | Never in the environment |
| Federated cloud credential | Until it expires, 1 hour at most (§4) | Allowed, scoped to the task |
| Token issued for one task | Until it is revoked or expires | One repository or resource, minimum permissions, revoked when the task no longer needs it |
| Placeholder, with the real credential added by a broker outside | No | Preferred for anything with write authority |
| Signing key held in a key service | The key cannot be taken | Preferred over any key file; every signature is logged |

- **Reading and controlling are different failures.** Someone who copies a file gets only what still
  works elsewhere. Code running inside can also use the broker, the signing service and the identity
  endpoint for as long as the environment lives. The rules above limit the first. The second is
  limited by narrow permissions, a short-lived environment, restricted outbound access and human
  approval on the merge.
- **Outbound access is part of the boundary.** Allow only the endpoints the task needs
  (`06_AgentZone/01_Agent_Standards.md` §3). Blocking inbound connections does not stop data leaving.
- **Source code and history are in scope.** Treat the checkout, uploaded files and the session
  transcript as readable, and keep secrets and restricted data out of them.
- **Plan the response before it is needed.** Each environment's design names its credentials, how
  long each one lives, and who can revoke it. After a suspected read, revoke first and investigate
  second: end the environment, revoke its tokens, and rotate anything that does not expire.

---

## 6️⃣ Data in Transit

- **TLS 1.2 or higher on every connection**; TLS 1.3 preferred. Plain HTTP only for local
  development on loopback.
- **Service-to-service traffic is authenticated**, not just encrypted: mTLS or signed short-lived
  tokens. Telemetry pushed from a Deployment Unit carries that unit's own identity.
- **Private connectivity** (private endpoints, VPC endpoints, Private Service Connect) where the
  provider offers it for the service in use.
- **Webhooks are verified** (signature checks such as GitHub's HMAC) before any processing.
- Certificates are issued and rotated automatically; no hand-managed certificates.

---

## 7️⃣ Data at Rest

- **Everything is encrypted at rest** with provider-managed KMS keys by default, and
  **customer-managed keys** where data classification or regulation requires it.
- **Public access is blocked by default** on buckets, disks, snapshots, and databases.
- **State is protected:** state buckets are encrypted, versioned, access-logged, and readable only
  by plan/apply identities.
- **Backups are encrypted** and restore-tested.
- Data is classified (public, internal, confidential, restricted); the class decides key type,
  retention, and residency.

---

## 8️⃣ Data in Model Context

- Credentials and secrets never enter prompts, tool outputs, logs, or span attributes.
- Telemetry collectors **redact** known secret patterns before export.
- Untrusted input (code, diffs, logs) is delimited and treated as data, never as instructions.
- Restricted data does not leave its boundary to reach a model; use a private model inside the
  boundary or do not send it.

---

## 9️⃣ Detection and Audit

- Cloud audit logs (AWS CloudTrail, GCP Cloud Audit Logs) and identity-provider logs flow into the
  independent observability stack, where they cannot be altered by the workloads they describe.
- Alerts on: IAM and policy changes, break-glass use, repeated failed sign-ins, public-access or
  encryption settings being disabled.
- Secret scanning runs on every commit and PR.

---

## 🔟 Enforced as Code

Each layer that can be checked automatically is a **TIER_0 policy** run by rig-scan on every plan
and PR — no model, no tokens, no reliance on memory. Policy ids appear in findings as `rule_id`.

| Policy | Rule |
| :--- | :--- |
| `SEC-001` | Storage (buckets, disks, databases, snapshots) has encryption at rest enabled |
| `SEC-002` | Public access is blocked on storage unless the unit is explicitly allow-listed |
| `SEC-003` | Load balancers and endpoints enforce TLS 1.2 or higher; no plain-HTTP listeners |
| `SEC-004` | No IAM users with access keys; no service account keys |
| `SEC-005` | No `*` actions on `*` resources; no basic/admin roles on workloads |
| `SEC-006` | OIDC trust policies pin repository, branch, and environment |
| `SEC-007` | State buckets are encrypted, versioned, and access-logged |
| `SEC-008` | Every Deployment Unit configures an authenticated telemetry collector |
| `SEC-009` | Audit logging is enabled in every account and project |
| `SEC-010` | No secrets in code or config (secret scanning) |
| `SEC-011` | No firewall or security-group rule allows `0.0.0.0/0` or `::/0` to management ports (SSH 22, RDP 3389) |
| `SEC-012` | Container images run as a non-root user, pin their base image by digest, carry no secrets in layers or build arguments, and pass the image scan (`00_UniversalStandards/12_Containers.md`) |
| `SEC-013` | Every released artifact has an SBOM and a pipeline signature with provenance, and deploys admit only artifacts whose signature verifies (`00_UniversalStandards/13_Supply_Chain.md`) |
| `SEC-014` | Every workload runs as its own service account: no instance or instance template outside the CI runner unit runs as the runner's identity, which can read the runner's GitHub App key |

A failing `SEC-*` policy blocks the change. Exceptions are granted per unit in a reviewed policy
file, with an owner and an expiry date.

### Gate thresholds — block on critical, report nothing else

Pipeline gates stay quiet: a change is blocked, and the pull request shows a finding, only when
it is critical. No noise below that line.

| Check type | Blocks on | Pull request shows |
| :--- | :--- | :--- |
| Format, lint errors, type check, compile (`terragrunt hcl fmt`, `tflint`, `tsc --noEmit`, `go vet`, Python compile) | Any failure (pass/fail, no severity) | The failure |
| Dependency and image scanners (`npm audit`, `pip-audit`, `trivy`) | **CRITICAL** severity, or any vulnerability on the **CISA KEV** list regardless of severity | Only the blocking findings |
| `govulncheck` | Of the vulnerabilities the code actually calls: **CRITICAL** severity, or a CISA KEV entry | Only the blocking findings |
| IaC and dependency scanners (`trivy fs`: vulnerabilities and misconfigurations) | **CRITICAL** severity, or a CISA KEV entry | Only the blocking findings |
| IaC scanners (`checkov`) | The `SEC-*` check list (hard-fail); all other checks soft-fail | Only the blocking findings |
| Static analysis (`semgrep`: language, secrets, and security-audit rulesets) | `ERROR` severity, Semgrep's top level | Only the blocking findings |
| Python static analysis (`bandit`) | **HIGH** severity with **HIGH** confidence | Only the blocking findings |
| Secret scanning (`gitleaks`, `SEC-010`) | Any finding | The finding, redacted |
| `SEC-*` policies | Always, whatever the severity | The failing policy |

- **KEV overrides severity.** A vulnerability that is being exploited in the wild blocks even when
  it is rated below critical. The gate reads a pinned, regularly refreshed copy of the KEV
  catalog, not a live call. **Status: gap** — the shared gate fetches the live feed on each run
  and fails closed when it cannot.
- **Below-critical findings are counted, not shown.** They go to a dashboard metric
  (`gate_findings_total{severity}`), never to the pull request, so a growing backlog is visible
  without adding noise.
- **New ones are the exception.** A dependency vulnerability of moderate, high or unknown severity
  that the change's merge base did not have blocks the change through the Policy Engine (QP-024 in
  `17_Quality_Policy_Engine.md`); a critical or KEV vulnerability quarantines it (QP-010). The
  backlog that already exists stays on the dashboard, so the line moves only forward.
- Every vulnerability scanner (`trivy`, `npm audit`, `pip-audit`, `govulncheck`) runs through one
  shared severity gate that maps findings to severity (the scanner's own, else OSV data), checks
  every alias against KEV, and applies this table (`15_Central_CI.md` §6). Open-source `checkov` has no severities, so it
  gates on check IDs instead.
- **Every pipeline runs every scanner that fits its stack.** The shared gate workflow runs them all;
  a scanner that exists only in a local benchmark or on one engineer's machine is a gap, not a
  control. Each `SEC-*` policy maps to the scanner check IDs that enforce it, kept next to the
  gate's check list.
- Exceptions follow the same reviewed policy file (owner and expiry); a KEV finding cannot be
  excepted past its CISA due date.

---

## Principle

Security is not a gate at the end; it is a property of every layer, checked on every change.
