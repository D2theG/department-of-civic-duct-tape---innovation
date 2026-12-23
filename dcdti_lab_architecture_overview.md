# Department of Civic Duct Tape & Innovation (DCDTI) — Security Lab Overview

**Document Purpose:** Enterprise Multi-Cloud Architecture & BGI Citizen Portal Overview  
**Cloud Footprint:** Multi-Cloud Enterprise Lab — **AWS, Google Cloud (GCP), and Microsoft Azure** *(with BGI Citizen Portal Engineering anchored on Azure)*  
**Security Platform Scope:** Palo Alto Networks **Cortex XSIAM** & **Cortex Cloud**, plus scoped **Prisma Cloud** validation for migration and feature-parity bridging  
**Companion Specification:** `docs/01-dcdti-std-001-reference-spec.md` (`DCDTI-STD-001` Rev 1.1)

---

## 1. Lab Purpose & Enterprise Multi-Domain Architecture Overview

Modern cloud and SOC security demonstrations frequently suffer from disconnected silos: an Application Security scanner evaluates an isolated toy repository, Cloud Security Posture Management (CSPM) audits an idle cloud account with no live traffic, and SIEM dashboards ingest synthetic alerts detached from real infrastructure.

The **Department of Civic Duct Tape & Innovation (DCDTI)** lab environment solves this by establishing a realistic, multi-cloud federal enterprise architecture spanning **Amazon Web Services (AWS), Google Cloud Platform (GCP), and Microsoft Azure**. Across these three cloud providers, distinct DCDTI bureaus and engineering sub-organizations operate heterogeneous workloads that unify **CNAPP, CSPM, DSPM, Application Security, CI/CD Pipeline Security, and SOC/CDR** into a single cohesive validation environment.

### Platform Validation & Prisma-to-Cortex Bridging Mandate

The enterprise lab is purpose-built to validate and demonstrate **Palo Alto Networks Cortex XSIAM** and **Cortex Cloud** operating together across AWS, GCP, and Azure—from shift-left code and pipeline checks through runtime cloud detection and SOC incident response. In addition, the architecture supports **targeted, scoped testing with Prisma Cloud** to evaluate side-by-side coexistence, migration workflows, and capability bridging into Cortex Cloud for specific controls where Cortex Cloud has not yet reached 100% feature parity with Prisma Cloud.

Built-in multi-operator isolation (`lab_owner`) across all three cloud providers and telemetry pipelines allows multiple engineers or presenters to deploy concurrent lab modules into shared AWS accounts, GCP projects, Azure subscriptions, and Cortex/Prisma tenants without resource collisions or dashboard cross-talk.

| Security Domain | Enterprise Multi-Cloud Anchor (AWS / GCP / Azure) | Primary Demonstration & Validation Outcomes |
| :--- | :--- | :--- |
| **Application Security (AppSec)** | Polyglot agency source repositories & container images | SAST, SCA, CycloneDX SBOM generation, and secret scanning across Cortex Cloud (and scoped Prisma Cloud AppSec bridging) |
| **CI/CD Pipeline Security** | Portable build orchestrators, multi-cloud IaC (Terraform), and container registries | Pre-merge IaC & manifest scanning, container image scanning/signing, and toggleable warn-vs-block promotion gates |
| **CSPM & Migration Bridging** | Greenfield & brownfield AWS accounts, GCP projects, and Azure subscriptions | Multi-cloud posture auditing, policy-as-code governance, and **Prisma Cloud → Cortex Cloud** policy migration / feature-parity gap testing |
| **DSPM** | Multi-cloud object stores & managed databases (S3, GCS, Azure Blob, cloud DBs) | Automated discovery and classification of synthetic citizen and agency records across low-, medium-, and high-criticality tiers |
| **CNAPP & Runtime (CDR/EDR)** | Managed Kubernetes (EKS, GKE, AKS), serverless, and cloud VM workloads | Cross-cloud attack-path graphing (toxic combinations of exposure, vulnerabilities, and IAM privileges) contrasted against hardened production targets |
| **SIEM & SOC Analytics** | Unified multi-cloud telemetry streaming into **Cortex XSIAM** | Cross-cloud XQL correlation, XDM normalization, Cloud Identity Engine (CIE) enrichment, and SBAC dashboards sliced by standardized tags and `lab_owner` |

---

## 2. Fictitious Agency Profile: Department of Civic Duct Tape & Innovation (DCDTI)

Framing the multi-cloud enterprise around an obviously satirical federal cabinet agency gives technical walkthroughs memorable narrative context—such as "Form 27B/6 civic duct-tape requisitions" and "cardboard pothole bridging permits"—while steering completely clear of real government branding or sensitive personal data patterns. Different bureaus and sub-organizations anchor workloads across AWS, GCP, and Azure to mirror real-world federal multi-cloud sprawl.

### Organizational Hierarchy, Orientation & Taglines

| Hierarchy Tier | Organization Name | Taxonomy Key | Role & Operational Orientation | Description & Official Tagline |
| :--- | :--- | :--- | :--- | :--- |
| **Parent Agency** | **Department of Civic Duct Tape & Innovation (DCDTI)** | `agency: dcdti` *(enterprise root)* | **Executive Cabinet Agency** — Multi-cloud federal oversight & modernization mandate | Chartered to keep aging municipal infrastructure upright through improvised fasteners and rapid digital transformation across AWS, GCP, and Azure.<br>*Tagline: "Holding Modern Governance Together, One Roll at a Time."* |
| **Operating Bureau (Org 1)** | **Bureau of Good Intentions (BGI)** | `org: bgi` | **Business Owner / Mission Program Office** — Public service delivery & citizen data custodian | Administers civic duct-tape requisitions, provisional pothole permits, and red-tape bypass waivers for the general public.<br>*Tagline: "Meaning Well Since Fiscal Year 1974."* |
| **Engineering Unit (Sub-Org 1A)** | **Citizen Portal Engineering (CPE)** | `sub_org: cpe` | **Product & Platform DevSecOps (Azure Anchor)** — Application development, IaC, and AKS operations | Builds, containerizes, and operates the **BGI Citizen Self-Service Portal** (`bgi-citizen-portal`) on **Microsoft Azure / AKS** across `dev`, `stage`, and `prod`.<br>*Tagline: "Move Fast and Patch Things."* |
| **Oversight Unit (Sub-Org 1C)** | **Office of Adhesive Oversight (OAO)** | `sub_org: oao` | **Bureau GRC & Audit** — Scoped compliance review | Audits BGI cloud posture and DSPM findings across Cortex Cloud / Prisma Cloud using Scope-Based Access Control (SBAC) restricted to `org: bgi`.<br>*Tagline: "Trust, Verify, Laminated."* |
| **Peer Bureau (Org 2)** | **Bureau of Provisional Infrastructure (BPI)** | `org: bpi` *(with `sub_org: sle`)* | **Secondary Business Unit** — Internal logistics, data & API engineering *(AWS / GCP / Multi-Cloud expansion)* | Operates companion internal APIs and data services (`bpi-adhesive-ledger` and peer cloud modules) to demonstrate cross-org and cross-cloud isolation.<br>*Tagline: "Permanent Solutions Are Out of Scope."* |
| **Agency OCIO/CISO (Org 3)** | **Office of the Chief Tape Officer (OCIO)** | `org: ocio` *(with `sub_org: cso`)* | **Enterprise SecOps & Cloud Foundation** — Multi-cloud SOC & platform governance | Administers shared AWS/GCP/Azure onboarding, Prisma-to-Cortex migration governance, and global SOC operations inside Cortex XSIAM. Its Cloud Platform Foundation unit (`plt`) also runs the agency's Windows-based IT asset tracker (`ocio-asset-tracker`) on Azure VMs.<br>*Tagline: "Centralized Adhesion, Federated Blame."* |

---

## 3. Unified Multi-Cloud Taxonomy, Directory Alignment & Identity Naming

Consistent metadata enables one-click filtering across AWS resource tags, GCP labels, Azure Resource Manager tags, Kubernetes namespaces and pods, DSPM data stores, Prisma Cloud account groups, and Cortex Cloud / Cortex XSIAM dashboards. Keeping all tag keys and values **strictly lowercase** (`^[a-z0-9_-]+$`) ensures compatibility with strict cloud providers (such as GCP label rules) and avoids split facets between case-insensitive cloud APIs and case-sensitive Kubernetes labels or XQL queries.

### The Core Five Cloud / SIEM / CSPM Tags

1. **`org`** (`bgi` | `bpi` | `ocio`): Identifies the fictitious owning Bureau or Executive Office across AWS, GCP, and Azure.
2. **`sub_org`** (`cpe` | `rpo` | `oao` | `sle` | `fdo` | `cso` | `plt`): Identifies the responsible engineering, business operations, or security sub-organization.
3. **`env`** (`dev` | `stage` | `prod`): Identifies the workload lifecycle stage. Shared multi-tenant foundation resources inherit `prod` to reflect the highest blast radius hosted on that infrastructure.
4. **`criticality`** (`low` | `medium` | `high`): Deterministic risk weight mapped 1:1 to `env` (`dev` → `low`, `stage` → `medium`, `prod` → `high`; shared foundation → `high`).
5. **`lab_owner`** (`^[a-z][a-z0-9-]{0,18}[a-z0-9]$`, e.g., `jane-doe`): Identifies the **real human engineer or CI runner** that deployed the respective lab stack, preventing naming collisions and isolating presenter views across shared cloud accounts and Cortex/Prisma tenants.

### Active Directory / Microsoft Entra ID Alignment & Group Naming

To extend this taxonomy into Identity Threat Detection & Response (ITDR/UEBA), cloud IAM / Attribute-Based Access Control (ABAC), and Cortex Cloud Identity Engine enrichment, human test personas and federated cloud workload identities map to the exact same organizational dimensions. *(Persona names are placeholders; they will be mapped to the pre-staged users of a Microsoft 365 E5 developer sandbox tenant.)*

* **Directory Attribute Mapping:** Standard directory fields (`companyName` → `dcdti`, `department` → `org`, `employeeOrgData.division` → `sub_org`) pair with Custom Security Attributes (`DCDTI_Gov.*`) carrying `env_scope`, `max_criticality`, `lab_owner`, and `identity_class` (distinguishing `real-lab-operator` accounts from `simulated-persona` accounts).
* **Predictable Identity & Scope Naming Syntax:**
  * **Directory Security & PIM Groups:** `grp-dcdti-[{lab_owner}-]{org}-{sub_org}-{env|shared}-{role}` (and `pim-dcdti-...` for Just-In-Time privileged elevation), e.g., `grp-dcdti-bgi-cpe-dev-engineer` or `pim-dcdti-bgi-cpe-prod-sre`.
  * **Cloud Workload / Federated Identities:** `id-dcdti-[{lab_owner}-]{org}-{sub_org}-{env|shared}-{purpose}`, e.g., `id-dcdti-bgi-cpe-shared-cicd-oidc`.
  * **Cortex XSIAM / Cortex Cloud Asset Groups (SBAC):** `ag-[{lab_owner}-]{org}-{sub_org}-{env}-{criticality}` alongside a presenter roll-up group `ag-owner-{lab_owner}` (mirroring equivalent Account/Resource Group scopes during Prisma Cloud bridging tests).

---

## 4. Workload Drill-Down: BGI Citizen Portal (`org:bgi` / `sub_org:cpe` on Microsoft Azure)

Within the broader multi-cloud DCDTI enterprise, **Citizen Portal Engineering (`cpe`)** represents our Microsoft Azure flagship workload build. By deploying a realistic, rebranded web application across tiered Kubernetes namespaces (`dev`, `stage`, and `prod`), pairing it with per-environment cloud data stores seeded with synthetic records, and stamping the unified five-key metadata taxonomy across every layer, the CPE module supports end-to-end operational scenarios—from shift-left pull request checks to multi-hop cloud attack-path correlation and SOC response. Built-in multi-operator isolation (`lab_owner`) also allows multiple engineers or presenters to deploy concurrent CPE stacks into a shared Azure subscription or Cortex XSIAM / Cortex Cloud tenant without naming collisions or dashboard cross-talk.

Rather than maintaining a brittle fork of an open-source codebase or running an opaque pre-built container image, CPE builds and operates `bgi-citizen-portal` through four cleanly separated layers on Azure:

### 4.1 Application Layer: Upstream-Clean Overlay on OWASP Juice Shop
* **Technology Stack:** Node.js 24 backend and Angular 22 single-page application frontend (OWASP Juice Shop v20.5.x baseline), built via a multi-stage container pipeline onto a minimal Google `distroless` Debian runtime image running as non-root UID `65532`.
* **Git Submodule + Additive Overlay Approach:** The official OWASP Juice Shop repository is referenced as an untouched Git submodule. During container build, custom BGI branding graphics (agency seal and favicon), OCI metadata labels (`org`, `sub_org`, `app`, `lab_owner`), and a custom configuration file are layered onto the compiled artifact.
* **Scanner Visibility & Agency UX:** Keeping the full upstream TypeScript source tree and `package-lock.json` inside the repository via the submodule gives Cortex Cloud (and Prisma Cloud AppSec comparison runs) complete SAST, SCA, and CycloneDX SBOM visibility—unlike thin `FROM` image wrappers—while allowing effortless upstream updates via a single submodule pointer bump. At runtime, CTF notifications and hints are disabled and the product catalog is replaced with satirical civic permits and duct-tape vouchers while retaining internal schema hooks so every underlying OWASP Top 10 vulnerability path remains active.

### 4.2 Infrastructure Layer: Greenfield Azure & Multi-Namespace AKS Posture Gradient
* **Technology Stack:** Modular Terraform (`azurerm` 5.x), Azure Virtual Network, Azure Container Registry (ACR), non-blocking Azure Policy tag-audit assignments, and a single Azure Kubernetes Service (AKS) cluster running Azure CNI with Cilium network policies and Microsoft Entra Workload Identity.
* **Cost-Effective Cluster with a Deliberate Posture Gradient:** Hosting `dev`, `stage`, and `prod` as distinct namespaces on one shared AKS cluster minimizes Azure compute cost while Kustomize overlays stamp environment-specific `org`, `sub_org`, `env`, `criticality`, and `lab_owner` metadata onto namespaces, deployments, pods, and Downward API container environment variables:

| AKS Namespace | Tag Slice (`env` / `criticality`) | Architectural Role & Security Posture Profile |
| :--- | :--- | :--- |
| **`bgi-citizen-portal-dev`** | `dev` / `low` | **Toxic-Combination Sandbox:** Publicly exposed workload with relaxed pod security contexts and mounted cloud credentials to the `dev` citizen filings storage account—illustrating an end-to-end CNAPP attack path from an internet-reachable vulnerable pod to sensitive cloud storage. |
| **`bgi-citizen-portal-stage`** | `stage` / `medium` | **Pre-Production Staging:** Production-equivalent pod specification reachable only inside the cluster (`ClusterIP`), serving as the final promotion step before `prod`. |
| **`bgi-citizen-portal-prod`** | `prod` / `high` | **Hardened Runtime Target:** Enforces non-root execution, read-only root filesystem (with ephemeral scratch mounts for logs/data), dropped Linux capabilities, `RuntimeDefault` seccomp, and Cilium East-West network policies—demonstrating defense in depth where infrastructure posture checks pass while Layer-7 application risks still require AppSec and runtime protection. |

### 4.3 Data Security (DSPM) Layer: Per-Environment Synthetic Azure Blob Storage
* **Technology Stack:** Three dedicated Azure Blob Storage Accounts (`dev`, `stage`, and `prod`—provisioned per environment so ARM account tags slice cleanly by `env` and `criticality`) populated by a deterministic Python fixture seeder.
* **Multi-Format Synthetic Test Fixtures:** Because Juice Shop's native runtime uses an ephemeral in-container SQLite file invisible to cloud DSPM scanners, the fixture generator seeds each environment's Blob storage with tagged CSV rebate filings, JSON applicant exports, unmanaged SQLite shadow backups, a simulated CUI-marked recall memo (`CUI//PROPIN//FEDCON`, deliberately tagged only `internal`, and also leaked through the portal's `/ftp` path), and zero-PII control documents. Row volumes scale across tiers (`15` in `dev`, `75` in `stage`, `250` in `prod`) using purely fictitious regex targets (custom `BGI-CID-*` citizen IDs, non-issuable tax-ID patterns, Luhn-valid sandbox payment tokens, and `.example` contact records).

### 4.4 CI/CD & Brokerless Cortex XSIAM / Cortex Cloud Telemetry Layer
* **Orchestrator-Agnostic Delivery Pipeline:** Build, scan, SBOM generation, DSPM seeding, and Kustomize promotion steps sit behind portable automation targets (`Makefile`), enabling consistent execution across GitHub Actions, GitLab CI, or Azure DevOps with Entra OIDC authentication. Pipeline gates support both **audit/warn mode** (allowing vulnerable artifacts to deploy and populate runtime Cortex Cloud / Prisma Cloud / XSIAM views) and **enforce/block mode** (demonstrating shift-left prevention).
* **Direct Cortex XSIAM & Cortex Cloud Telemetry:** Avoiding intermediate Azure Log Analytics storage overhead, CPE telemetry streams directly into the Cortex platform (with optional parallel read-only cloud connectors for scoped Prisma Cloud parity tests):
  1. **Cloud Posture & DSPM Onboarding:** Natively ingests Azure ARM tags (`org`, `sub_org`, `env`, `criticality`, `lab_owner`) into Cortex Cloud (and scoped Prisma Cloud connectors where applicable) for asset inventory, CSPM compliance, and DSPM classification.
  2. **Application & Pod Logs:** An AKS **Fluent Bit** DaemonSet tails portal container logs, hoists the five Kubernetes pod taxonomy labels into top-level JSON properties, and posts newline-delimited JSON directly to an XSIAM **Custom HTTP Collector** (normalized into XDM via a custom Data Model Rule).
  3. **Azure Control-Plane & Storage Data-Plane Logs:** Azure Diagnostic Settings forward AKS Kubernetes audit logs and Blob read/write/delete events to an **Azure Event Hub** owned by Cyber & Sticky Operations (`org: ocio` / `sub_org: cso`), which XSIAM reads with a listen-only connection string, where a collision-free XSIAM **Lookup Dataset** (`{aks_cluster}/{namespace}` and `{storage_account}`) joins all five taxonomy fields without overriding Palo Alto's built-in Marketplace XDM rules.
  4. **Container & Node Runtime (EDR/CDR):** The **Cortex XDR / XSIAM Kubernetes Agent** DaemonSet captures process, file, network, and IMDS activity across AKS worker nodes (complementing scoped Prisma Cloud Defender comparisons if evaluated on dedicated test nodes).