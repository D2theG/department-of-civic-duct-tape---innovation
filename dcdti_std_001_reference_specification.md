# DCDTI-STD-001: Multi-Cloud Organization, Taxonomy, Identity & Application Engineering Specification

**Document ID:** `DCDTI-STD-001` (Enterprise System of Record)  
**Revision:** `1.3` **DRAFT** (Three-level `org` / `division` / `sub_org` hierarchy; see §9 for the change from `1.2` and its rollout status)  
**Cloud Footprint:** Microsoft Azure (`division: bgi`; `division: ocio` Windows workloads), Amazon Web Services (`division: bpi`; `division: os`), Google Cloud Platform (`division: bpi` / analytics), and Multi-Cloud Enterprise Foundation (`division: ocio`); every resource carries `org: dcdti`  
**Security Platform Scope:** Palo Alto Networks **Cortex XSIAM** & **Cortex Cloud**, plus scoped **Prisma Cloud** validation for migration and feature-parity bridging  

---

## 1. Complete Organization Hierarchy & Persona Registry

The Department is modelled in **three levels, one tag key per level**: `org` (always `dcdti`, the Department), `division` (an office or bureau: `os`, `bgi`, `bpi`, `ocio`) and `sub_org` (an operating unit, such as `cpe`). Unit codes are unique across the whole Department, so a `sub_org` value names one unit on its own without repeating its division. Each level has its own key because tag-based scoping in every platform this lab uses (Cortex / Prisma asset groups, AWS ABAC, Azure Policy, Kubernetes label selectors) matches whole values only; a level that had to be found by prefix could not be scoped. §2.4 maps the three levels onto each platform's own hierarchy.

All organizational identifiers use **strictly lowercase ASCII** (`^[a-z0-9_-]+$`) so keys evaluate identically across AWS resource tags, strict GCP labels, case-insensitive Azure Resource Manager APIs, and case-sensitive Kubernetes labels and Cortex XSIAM XQL queries.

### 1.1 Agency Structural Matrix (Multi-Cloud Enterprise)

| Tier | Parent | Canonical Code | Full Official Name | Primary Cloud Anchor | Functional Orientation & Lab Security Role | Official Tagline |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Cabinet Agency (Root)** | Executive Branch | `org: dcdti` | **Department of Civic Duct Tape & Innovation** | Multi-Cloud Root (AWS Org / GCP Org / Azure Tenant) | Federal parent department & federated identity root (`dcdti.gov.example`) | *"Holding Modern Governance Together, One Roll at a Time."* |
| **Division 0 (Secretary's Office)** | `org: dcdti` | `division: os` | **Office of the Secretary** | **AWS (EKS + CodeCommit)** | The Secretary and the Secretary's immediate staff; department-level offices sit under it | *"Every Voice, Firmly Attached."* |
| **Sub-Org 0A (Public Affairs)** | `division: os` | `sub_org: opa` | **Office of Public Affairs** | **AWS (EKS + CodeCommit)** | Department-level public engagement on the Secretary's behalf; owns **App 4 (`dcdti-roll-call`)**, the Department's public social feed, and its AWS-native CI/CD | *"Every Voice, Firmly Attached."* |
| **Division 1 (Operating Bureau)** | `org: dcdti` | `division: bgi` | **Bureau of Good Intentions** | **Microsoft Azure** | Public citizen services, municipal permitting, and external portal risk owner | *"Meaning Well Since Fiscal Year 1974."* |
| **Sub-Org 1A (App Dev)** | `division: bgi` | `sub_org: cpe` | **Citizen Portal Engineering** | **Azure (AKS + Blob)** | Owns **App 1 (`bgi-citizen-portal`)**, AKS namespaces, CI/CD pipelines, and citizen DSPM Blob stores | *"Move Fast and Patch Things."* |
| **Sub-Org 1B (Business Ops)** | `division: bgi` | `sub_org: rpo` | **Requisition & Permit Operations** | Azure / SaaS | Non-technical caseworkers generating baseline administrative portal & storage read telemetry | *"Every Waiver Stamped Eventually."* |
| **Sub-Org 1C (Bureau GRC)** | `division: bgi` | `sub_org: oao` | **Office of Adhesive Oversight** | Azure (Read-Only) | Scoped SBAC consumer (`division: bgi` read-only across Cortex Cloud, Prisma Cloud, and XSIAM) | *"Trust, Verify, Laminated."* |
| **Division 2 (Operating Bureau)** | `org: dcdti` | `division: bpi` | **Bureau of Provisional Infrastructure** | **AWS & GCP** | Inter-agency adhesive logistics, warehouse APIs, and civic telemetry analytics | *"Permanent Solutions Are Out of Scope."* |
| **Sub-Org 2A (App Dev)** | `division: bpi` | `sub_org: sle` | **Supply Ledger Engineering** | **AWS (EKS / RDS / S3)** & **GCP (GKE / GCS)** | Owns **App 2 (`bpi-adhesive-ledger`)** and cross-cloud data pipelines for multi-cloud CNAPP/DSPM contrast | *"Eventually Consistent Tape Counts."* |
| **Sub-Org 2B (Field Ops)** | `division: bpi` | `sub_org: fdo` | **Field Dispatch Operations** | AWS / GCP API Clients | Exercises authenticated service-to-service API traffic and cross-cloud IAM federation | *"On Site With Two Rolls to Spare."* |
| **Division 3 (Agency OCIO/CISO)** | `org: dcdti` | `division: ocio` | **Office of the Chief Tape Officer** | **Multi-Cloud (AWS + GCP + Azure)** | Enterprise IT foundation, identity federation, Prisma-to-Cortex migration governance, and global SOC | *"Centralized Adhesion, Federated Blame."* |
| **Sub-Org 3A (SecOps/SOC)** | `division: ocio` | `sub_org: cso` | **Cyber & Sticky Operations** | Multi-Cloud → **Cortex XSIAM** | Global Cortex XSIAM / Cortex Cloud administrators, Prisma bridging evaluators, and SOC analysts | *"Peeling Back Every Layer."* |
| **Sub-Org 3B (Cloud Foundation)** | `division: ocio` | `sub_org: plt` | **Cloud Platform Foundation** | Multi-Cloud IaC & IdP | Manages Terraform state, AWS/GCP/Azure onboarding connectors, and Entra ID federation; owns **App 3 (`ocio-asset-tracker`)**, the agency's Windows-based IT asset tracker on Azure VMs | *"Zero Trust, Double-Sided Tape."* |

### 1.2 Canonical Directory Test Personas (Simulated Agency Accounts)

*Sandbox mapping: the lab tenant is a Microsoft 365 E5 developer sandbox. Each persona role below is played by one of its pre-staged users (**Sandbox user** column), who keeps their own name and UPN; the original display names and the `dcdti.gov.example` domain are kept only as role labels. The roles, `division` / `sub_org` attributes (every persona has `org: dcdti`) and group memberships are the binding part of this table. The full directory mapping and org chart (all sandbox users, titles and managers) live in [`identity/`](identity/README.md).*

*Note: In a shared multi-operator Entra ID lab tenant, simulated UPNs may optionally include the deployer slug (`{persona}.{lab_owner}@dcdti.gov.example`) and carry `DCDTI_Gov.identity_class = "simulated-persona"`, distinguishing them from real human lab operators (`real-lab-operator`).*

| Persona (role label) | Sandbox user | Base UPN (`@dcdti.gov.example`) | `division` | `sub_org` | Cloud Scope | Job Title & Primary Group Membership | Intended Demo Use Case |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Alex Mercer** | Johanna Lorenz | `a.mercer@...` | `bgi` | `cpe` | Azure | Lead Portal Eng (`grp-dcdti-bgi-cpe-dev-engineer`, `pim-dcdti-bgi-cpe-prod-sre`) | Commits code/IaC, deploys to Azure `dev`, elevates via PIM for `prod` fixes |
| **Samira Patel** | Joni Sherman | `s.patel@...` | `bgi` | `cpe` | Azure | AppSec & QA Eng (`grp-dcdti-bgi-cpe-stage-qa`) | Triggers CI/CD AppSec gates (SAST, SCA, IaC, and image scans) and compares Prisma/Cortex AppSec PR findings |
| **Milton Waddams** | Lynne Robbins | `m.waddams@...` | `bgi` | `rpo` | Azure | Senior Permit Clerk (`grp-dcdti-bgi-rpo-prod-clerk`) | Normal business portal operator & baseline Azure Blob report reader |
| **Dana Scully-Tape** | Pradeep Gupta | `d.scully@...` | `bgi` | `oao` | Azure | Bureau Auditor (`grp-dcdti-bgi-oao-shared-auditor`) | Demonstrates Cortex / Prisma SBAC restricted strictly to `division: bgi` assets |
| **Marcus Vance** | Henrietta Mueller | `m.vance@...` | `bpi` | `sle` | AWS / GCP | Principal Ledger API Dev (`grp-dcdti-bpi-sle-dev-engineer`) | Operates AWS/GCP `bpi` workloads; demonstrates cross-cloud / cross-bureau isolation |
| **Elena Rostova** | Alex Wilber | `e.rostova@...` | `ocio` | `cso` | AWS / GCP / Azure | Lead XSIAM SOC Analyst (`grp-dcdti-ocio-cso-shared-secops`) | Unscoped multi-cloud SOC responder across AWS, GCP, and Azure telemetry |

---

## 2. Multi-Cloud / SIEM / CSPM Tagging Specification

### 2.1 Mandatory Primary Taxonomy Keys (The Core Six)

Every taggable AWS, GCP, and Azure resource, Kubernetes namespace/pod, seeded object-storage artifact, and normalized SIEM event carries these six primary keys:

| Tag / Label Key | Validation Regex | Allowed / Example Values | Multi-Cloud Governance, Normalization & Inheritance Rule |
| :--- | :--- | :--- | :--- |
| **`org`** | `^dcdti$` | `dcdti` | The Department: the one anchor every resource, identity and event shares, so all offices and bureaus aggregate under a single value. Maps to AD `company` / SCIM `organization` (§2.4). |
| **`division`** | `^(os\|bgi\|bpi\|ocio)$` | `os`, `bgi`, `bpi`, `ocio` | The owning office or bureau. Maps to AD `division` and to an XSIAM / Xpanse business unit (§2.4). Scope a bureau (for example the BGI auditor) with `division = bgi`. |
| **`sub_org`** | `^(opa\|cpe\|rpo\|oao\|sle\|fdo\|cso\|plt)$` | `opa`, `cpe`, `rpo`, `oao`, `sle`, `fdo`, `cso`, `plt` | The operating engineering, business, or oversight unit. **Unit codes are unique Department-wide**: a new unit takes a code no other division uses, so `sub_org` alone identifies the unit and its division. Each unit belongs to exactly one `division` (§1.1); a resource's `division` must be its `sub_org`'s parent. Maps to AD `department` (§2.4). |
| **`env`** | `^(dev\|stage\|prod)$` | `dev`, `stage`, `prod` | Workload lifecycle stage. Shared multi-tenant foundation resources (shared VPC/VNet, EKS/GKE/AKS cluster, registries) inherit `prod` to reflect highest hosted blast radius. |
| **`criticality`** | `^(low\|medium\|high)$` | `low`, `medium`, `high` | Deterministic risk weight bound 1:1 to `env` (`dev` → `low`, `stage` → `medium`, `prod` → `high`; shared foundation → `high`). |
| **`lab_owner`** | `^[a-z][a-z0-9-]{0,18}[a-z0-9]$` | `jane-doe`, `bsmith`, `ci-nightly` | **Normalized slug of the real human engineer (or CI runner) that deployed the stack.** Lowercase alphanumeric + hyphens only (satisfies GCP label rules, K8s labels, and RFC-1123 hostnames). |

### 2.2 Secondary Operational & Bridging Keys

| Tag / Label Key | Allowed / Canonical Values | Where Applied | Operational Purpose |
| :--- | :--- | :--- | :--- |
| **`lab_owner_email`** | Standard email (`jane.doe@company.com`) | AWS Tags & Azure RG Tags *(omitted on GCP/K8s due to `@` character restrictions)* | Routable contact for FinOps billing alerts and idle-lab reaper notifications. |
| **`lab_ttl_date`** | `^\d{4}-\d{2}-\d{2}$` (`2026-12-27`) | AWS Account/Resource Tags, GCP Labels, Azure RGs | Target expiration date for automated multi-cloud cleanup scripts. |
| **`app`** | `bgi-citizen-portal`, `bpi-adhesive-ledger`, `ocio-asset-tracker`, `dcdti-roll-call`, `xsiam-telemetry` | AWS/GCP/Azure resources, K8s `app.kubernetes.io/name`, OCI labels | Links source repo, container image, running K8s workload, and data stores into one application entity. Tag a resource with the app it serves, not the team that runs it (that is `division`/`sub_org`): telemetry plumbing deployed for one app carries that app's slug. `xsiam-telemetry` is reserved for telemetry shared by several apps. |
| **`component`** | `platform`, `compute`, `identity`, `data-store`, `xsiam-telemetry`; App 4 adds `cluster`, `registry`, `pipeline`, `state`, `ingress`, `workload` | AWS/GCP/Azure resources (every taggable resource); same idea as the K8s `app.kubernetes.io/component` label | What the resource does inside its app: `platform` (resource group, network, cluster, registry), `compute` (virtual machines that run the application tier), `identity` (managed identities), `data-store` (application data storage, including database servers), `xsiam-telemetry` (log transport and collector state). App 4 splits `platform` further: `cluster` (EKS control plane, nodes, add-ons), `registry` (ECR), `pipeline` (CodeCommit, CodePipeline, CodeBuild), `state` (Terraform state bucket), `ingress` (ALB), `workload` (Kubernetes objects). Lets Cortex group or filter one app's assets by layer. |
| **`data_class`** | `public`, `internal`, `citizen-pii-synthetic`, `cui-synthetic`, `audit-telemetry` | S3 Buckets, GCS Buckets, Azure Storage Accounts | Compares declared tag intent (`data_class`) against actual DSPM content classification findings. |
| **`sec_plane`** | `cortex-native`, `prisma-bridge-eval` | Optional resource/connector scoping tag | Marks specific workloads included in scoped **Prisma Cloud → Cortex Cloud** parity/migration tests. |
| **`owned_by`** | The owning `sub_org` value (`cpe`) | AWS, GCP and Azure resources *(optional in `1.3`)* | Cortex XSIAM reads the case-sensitive cloud tag keys `owner` and `owned_by` into the asset's **Owners** field, used for owner filters and issue assignment. Carrying the owning unit here gives every asset an owner without a manual step. |
| **`managed_by`** | `terraform`, `kustomize`, `manual-rogue` | AWS, GCP, Azure & K8s manifests | Highlights out-of-band console drift (`manual-rogue`) during CSPM governance demos. |

### 2.3 Cross-Cloud & Security Platform Representation Matrix

| Control / Telemetry Plane | Native Mechanism | Key Syntax | Example (`dev` Workload by `jane-doe`) | Enforcement / Propagation Method |
| :--- | :--- | :--- | :--- | :--- |
| **1. CLI / CI-CD Entrypoint** | `Makefile` / Pipeline Env | `LAB_OWNER`, `TF_VAR_lab_owner` | `LAB_OWNER=jane-doe` | Auto-derived from `az account show`, `aws sts`, `gcloud config`, or `git config user.email` |
| **2. Microsoft Azure (ARM)** | Resource & RG `tags` map | `org`, `division`, `sub_org`, `env`, `criticality`, `lab_owner` | `org="dcdti"`, `division="bgi"`, `sub_org="cpe"`, `env="dev"`, `criticality="low"`, `lab_owner="jane-doe"` | Terraform `default_tags` / `local.env_tags` + Azure Policy `audit-tag-*` (`enforce = false`) |
| **3. Amazon Web Services** | Provider `default_tags` & S3 Tags | `org`, `division`, `sub_org`, `env`, `criticality`, `lab_owner` | `org="dcdti"`, `division="bpi"`, `sub_org="sle"`, `env="dev"`, `criticality="low"`, `lab_owner="jane-doe"` | AWS Terraform `default_tags` + AWS Config `required-tags` rule (audit mode) |
| **4. Google Cloud (GCP)** | Resource `labels` map | `org`, `division`, `sub_org`, `env`, `criticality`, `lab_owner` | `org="dcdti"`, `division="bpi"`, `sub_org="sle"`, `env="dev"`, `criticality="low"`, `lab_owner="jane-doe"` | GCP Terraform `labels` (strictly lowercase/hyphenated slug passes GCP validation) |
| **5. OCI Container Images** | Dockerfile `LABEL` (`--build-arg`) | `org`, `division`, `sub_org`, `app`, `lab_owner` | `LABEL org="dcdti" division="bgi" sub_org="cpe" app="bgi-citizen-portal" lab_owner="jane-doe"` | Baked at `docker build` (`env`/`criticality` stamped at K8s deploy time) |
| **6. Kubernetes (AKS/EKS/GKE)** | Namespace & Pod `metadata.labels` | `org`, `division`, `sub_org`, `env`, `criticality`, `lab_owner` | `org: dcdti`, `division: bgi`, `sub_org: cpe`, `env: dev`, `criticality: low`, `lab_owner: jane-doe` | Kustomize `labels` transformer + ephemeral deploy-time `kustomize edit set label` for `lab_owner` |
| **7. In-Container Process Env** | Kubernetes Downward API `env` | `ORG`, `DIVISION`, `SUB_ORG`, `ENV`, `CRITICALITY`, `LAB_OWNER` | `ORG=dcdti`, `DIVISION=bgi`, `SUB_ORG=cpe`, `ENV=dev`, `CRITICALITY=low`, `LAB_OWNER=jane-doe` | `valueFrom.fieldRef.fieldPath: metadata.labels['...']` in base Deployment spec |
| **8. Cortex Cloud & Prisma Cloud** | Asset Tags / Account & Asset Groups | `ag-{lab_owner}-{division}-{sub_org}-{env}-{crit}` | Dynamic filter `tags.lab_owner = jane-doe`; bureau scope `tags.division = bgi` | Parallel read-only cloud onboarding supports side-by-side Prisma → Cortex parity checks |
| **9. Cortex XSIAM App & Cloud Logs** | Fluent Bit JSON keys + Lookup Dataset | `lab_owner`, `org`, `division`, `sub_org`, `env`, `criticality` | Top-level JSON columns & `bgi_taxonomy_lookup` composite key join | Preserves native Marketplace XDM rules for AWS CloudTrail, GCP Audit, and Azure Event Hub logs |

### 2.4 Cross-Platform Hierarchy Mapping

The three org levels map onto each platform's own hierarchy as follows. Every platform names the middle level differently; the tag key stays `division`. All scoping is exact match on whole values (§1).

| Platform | `org` (`dcdti`) | `division` (`bgi`) | `sub_org` (`cpe`) | Scoping mechanism | Source |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **AD (on-prem)** | `company` | `division` | `department` | OU path `OU=cpe,OU=bgi,OU=dcdti` mirrors the levels | Standard schema *(to verify)* |
| **Microsoft Entra ID** | `companyName` | `employeeOrgData.division` | `department` | Custom security attributes `DCDTI_Gov.*` (§3) | Standard properties *(to verify)* |
| **SCIM enterprise user (RFC 7643)** | `organization` | `division` | `department` | Provisioning into AWS IAM Identity Center and SaaS | RFC 7643 *(to verify)* |
| **AWS** | Organization; resource tag `org` | OU (`bgi`); tag `division` | account or OU; tag `sub_org` | ABAC on `aws:ResourceTag/*` and `aws:PrincipalTag/*`; IAM Identity Center attributes for ABAC from the SCIM fields above | *(to verify which SCIM fields Identity Center accepts)* |
| **Azure** | Tenant root management group; tag `org` | management group `bgi`; tag `division` | subscription or resource group; tag `sub_org` | Azure Policy `audit-tag-*`, ABAC conditions | *(to verify)* |
| **Google Cloud** | Organization node; label `org` | folder `bgi`; label `division` | folder `cpe` (projects below); label `sub_org` | IAM inherits down folders; Resource Manager tags (fixed allowed values) for IAM conditions and org policy. Cloud Identity users have `department` and `costCenter` but no `division`: use a custom schema attribute or the OU path | *(to verify)* |
| **GitLab** | top-level group `dcdti` | subgroup `dcdti/bgi` | subgroup `dcdti/bgi/cpe` | Group membership inherits down; SAML group links map Entra groups to each level. User profiles carry no org attributes. Today's projects sit in flat top-level groups (`dcdti-bgi-citizen-portal-engineering`); regrouping changes paths, not project IDs, and is a separate migration (§9) | *(to verify)* |
| **ServiceNow (CSDM)** | Company (`core_company`) | Business Unit (`business_unit`) | Department (`cmn_department`) | CMDB CIs take cloud tags as key/value records; `app` maps to a Business Application. XSIAM reads `ServiceNow:owned_by` / `ServiceNow:managed_by` into asset Owners | *(to verify, except the XSIAM Owners keys)* |
| **Cortex Xpanse / XSIAM ASM** | parent business unit `DCDTI` | child business unit (Bureau of Good Intentions) | child business unit per `sub_org` | Business units nest, but assignments **and the access built on them are not inherited**: assign each asset to both its division and its sub_org unit, or scope users to every unit they need. Business units are created by Xpanse or Customer Success, not in the tenant, and asset uploads must spell them exactly. Xpanse SBAC also scopes on tags (a user sees items with at least one permitted tag) | Cortex docs: Manage Business Units, Manage User Scope, Attack surface assets |
| **Cortex XSIAM / Cortex Cloud assets** | tag `org` | tag `division` | tag `sub_org` | SBAC only through **dynamic asset groups**, on attributes including **Tags** and **Hierarchy Path** (also Organization, Account Name, Business Application Names, Kubernetes cluster/namespace, Repository Name, Resource Group). Tag `owner` / `owned_by` fill the asset **Owners** field | Cortex docs: Asset groups, Asset ownership |
| **Cortex XDM** | n/a | n/a | n/a | `xdm.source.user` / `xdm.source.identity` have `ou`, `dn`, `title`, `location`, `groups`, `roles` and no company, division or department field: identity hierarchy travels in the AD OU path; resource hierarchy joins from the taxonomy lookup dataset (§2.3 row 9) | Cortex docs: XDM schema |

Display names are fixed once per value and used identically wherever a platform matches names exactly (Xpanse business units, ServiceNow, Entra): `dcdti` = "Department of Civic Duct Tape & Innovation", `os` = "Office of the Secretary", `bgi` = "Bureau of Good Intentions", `bpi` = "Bureau of Provisional Infrastructure", `ocio` = "Office of the Chief Tape Officer", and each `sub_org` its §1.1 name.

---

## 3. Active Directory & Microsoft Entra ID Metadata Mapping

Microsoft Entra ID serves as the central enterprise Identity Provider (IdP) across Azure RBAC, AWS IAM Identity Center (SAML/SCIM), and GCP Workforce Identity Federation. The three org levels use the directory's standard attributes, in the standard order (company, division, department), so they provision through SCIM's enterprise user schema (`organization`, `division`, `department`) without custom mapping. Revision `1.2` mapped `org` to `department` and `sub_org` to `division`; `1.3` reverses that.

| Governance Dimension | Hybrid AD LDAP Attribute | Microsoft Entra ID Property | Entra Custom Security Attribute (`DCDTI_Gov`) | Federated OIDC / SAML Claim | Example (`a.mercer` vs. Real Operator) | Multi-Cloud Security Consumer |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Org (`org`)** | `company` | `companyName` | `DCDTI_Gov.org` | `org` / `aws:PrincipalTag/org` | `dcdti` (every user) | Tenant-wide directory scoping across Azure, AWS, and GCP |
| **Division (`division`)** | `division` | `employeeOrgData.division` | `DCDTI_Gov.division` | `division` / `aws:PrincipalTag/division` | `bgi` (`os` for the Secretary and the Secretary's staff) | Cortex XSIAM CIE ownership, SBAC, and AWS/Azure ABAC session tags |
| **Sub-Org (`sub_org`)** | `department` | `department` | `DCDTI_Gov.sub_org` | `sub_org` / `aws:PrincipalTag/sub_org` | `cpe` (`opa` for public affairs staff) | Attributes git commits, CLI actions, and K8s RBAC events to sub-org |
| **Directory placement** | OU path / `distinguishedName` | *(synced from AD)* | N/A | N/A | `OU=cpe,OU=bgi,OU=dcdti,...` | XDM has no company, division or department field; it carries `xdm.source.user.ou` and `xdm.source.user.dn`, so an OU path that mirrors the hierarchy puts all three levels in every identity event (§2.4) |
| **Authorized Env Scope** | `extensionAttribute1` | `onPremisesExtensionAttributes.extensionAttribute1` | `DCDTI_Gov.env_scope` | `env_scope` | `["dev","stage"]` | Cloud ABAC storage conditions matching resource `env` tag |
| **Max Criticality Clearance** | `extensionAttribute2` | `onPremisesExtensionAttributes.extensionAttribute2` | `DCDTI_Gov.max_criticality` | `criticality_max` | `medium` *(JIT to `high`)* | Gates PIM elevation and weights identity blast-radius scoring |
| **Deploying Lab Owner** | `extensionAttribute3` | `onPremisesExtensionAttributes.extensionAttribute3` | `DCDTI_Gov.lab_owner` | `lab_owner` | `jane-doe` | Binds simulated personas and real deployers to presenter's XSIAM slice |
| **Identity Class** | `employeeType` | `employeeType` | `DCDTI_Gov.identity_class` | `id_class` | `simulated-persona` \| `real-lab-operator` \| `workload-mi` | Separates presenter admin actions from demo persona traffic in UEBA |

---

## 4. Standardized Identity & Group Naming Convention

### 4.1 Positional Naming Syntax

*Every name keeps its `1.2` spelling: the `{org}` position of `1.2` is now `{division}`, which holds the same bureau codes, so `grp-dcdti-{division}-{sub_org}-...` gives the same `grp-dcdti-bgi-cpe-...` as before, and no group, identity or asset group is renamed. `dcdti` in a name is the `org` value.*

* **Standard Entra / AD Security Groups:** `grp-dcdti-[{lab_owner}-]{division}-{sub_org}-{dev|stage|prod|shared}-{role}`
* **PIM-Eligible Privileged Groups:** `pim-dcdti-[{lab_owner}-]{division}-{sub_org}-{prod|shared}-{role}`
* **Cloud Workload Identities (Azure MI / AWS IAM Role / GCP SA):** `id-dcdti-{lab_owner}-{division}-{sub_org}-{dev|stage|prod|shared}-{purpose}`
* **Kubernetes ServiceAccounts (in-namespace):** `sa-{app}-{purpose}`
* **Cortex XSIAM / Cortex Cloud Per-Tier Asset Groups:** `ag-{lab_owner}-{division}-{sub_org}-{dev|stage|prod}-{low|medium|high}`
* **Cortex XSIAM / Prisma Cloud Presenter Roll-Up Scope:** `ag-owner-{lab_owner}` *(dynamic filter: `tag = lab_owner:{lab_owner}`)*
* **Cortex XSIAM / Cortex Cloud Division Roll-Up Scope:** `ag-{lab_owner}-{division}` *(dynamic filter: `tag = division:{division}` and `tag = lab_owner:{lab_owner}`)*

### 4.2 Master Group & Workload Identity Registry

| Base Identity / Group Pattern *(insert `{lab_owner}` per §4.1)* | Type | `division` / `sub_org` | Cloud / Env Scope | Cloud IAM / RBAC Assignment | Kubernetes RBAC | Cortex XSIAM / Cortex Cloud / Prisma Scope |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`grp-dcdti-bgi-cpe-dev-engineer`** | Security Group | `bgi` / `cpe` | Azure (`dev`) | `Reader` on RG; `Storage Blob Data Contributor` on `stbgicpedev*`; `AcrPush` | `edit` on `bgi-citizen-portal-dev` | Scoped Viewer (`ag-*-bgi-cpe-dev-low`) |
| **`grp-dcdti-bgi-cpe-stage-qa`** | Security Group | `bgi` / `cpe` | Azure (`stage`) | `Reader` on RG; `Storage Blob Data Reader` on `stbgicpestage*` | `view` on `bgi-citizen-portal-stage` | Scoped Viewer (`ag-*-bgi-cpe-stage-medium`) |
| **`pim-dcdti-bgi-cpe-prod-sre`** | PIM Group | `bgi` / `cpe` | Azure (`prod`) | JIT `Storage Blob Data Reader` on `stbgicpeprod*` + AKS Cluster User | JIT `admin` on `bgi-citizen-portal-prod` | Scoped Responder (`ag-*-bgi-cpe-prod-high`) |
| **`grp-dcdti-bgi-cpe-shared-platform`** | Security Group | `bgi` / `cpe` | Azure (`shared`) | `Contributor` on `rg-dcdti-{lab_owner}-bgi-cpe-*` | `cluster-admin` (bootstrap) | AppSec & Posture Lead (`division: bgi` / `sub_org: cpe`) |
| **`grp-dcdti-bgi-rpo-prod-clerk`** | Security Group | `bgi` / `rpo` | Azure (`prod`) | `Storage Blob Data Reader` on `stbgicpeprod*` (`filings/` ABAC) | None (Portal app user) | Monitored Business Persona (UEBA) |
| **`grp-dcdti-bgi-oao-shared-auditor`** | Security Group | `bgi` / `oao` | Azure (`shared`) | `Security Reader` across `division: bgi` Azure RGs | Read-only `view` on `bgi-*` | Read-Only Compliance Auditor (`ag-*-bgi`, the division roll-up) |
| **`grp-dcdti-bpi-sle-dev-engineer`** | Security Group | `bpi` / `sle` | AWS / GCP (`dev`) | AWS `PowerUserAccess` (scoped to `bpi-dev`) / GCP `roles/container.developer` | `edit` on `bpi-adhesive-ledger-dev` | Scoped Viewer (`ag-*-bpi-sle-dev-low`) |
| **`pim-dcdti-bpi-sle-prod-sre`** | PIM Group | `bpi` / `sle` | AWS / GCP (`prod`) | JIT AWS SSO `bpi-prod-sre` Permission Set / GCP `roles/viewer` + JIT admin | JIT `admin` on `bpi-adhesive-ledger-prod` | Scoped Responder (`ag-*-bpi-sle-prod-high`) |
| **`grp-dcdti-ocio-cso-shared-secops`** | Security Group | `ocio` / `cso` | Multi-Cloud | Azure `Security Reader`, AWS `SecurityAudit`, GCP `roles/iam.securityReviewer` | Cluster-wide `view` across clouds | Global XSIAM / Cortex Cloud / Prisma Bridging Admin |
| **`id-dcdti-{lab_owner}-bgi-cpe-shared-cicd-oidc`** | Managed Identity | `bgi` / `cpe` | Azure (`shared`) | `AcrPush`, AKS deploy, Terraform state contributor on owner RG | OIDC deploy binding | CI/CD Scanner API Identity |
| **`id-dcdti-{lab_owner}-bgi-cpe-dev-portal-pod`** | Managed Identity | `bgi` / `cpe` | Azure (`dev`) | Over-scoped `Storage Blob Data Contributor` on `stbgicpedev*` *(CNAPP attack path)* | Bound to `sa-bgi-citizen-portal-app` (`dev`) | Monitored Non-Human Workload Identity |
| **`id-dcdti-{lab_owner}-bgi-cpe-stage-portal-pod`** | Managed Identity | `bgi` / `cpe` | Azure (`stage`) | `Storage Blob Data Reader` on `stbgicpestage*` | Bound to `sa-bgi-citizen-portal-app` (`stage`) | Scoped Non-Human Workload Identity |
| **`id-dcdti-{lab_owner}-bgi-cpe-prod-portal-pod`** | Managed Identity | `bgi` / `cpe` | Azure (`prod`) | Least-privilege / zero direct Blob write access | Bound to `sa-bgi-citizen-portal-app` (`prod`) | Hardened Non-Human Workload Baseline |
| **`grp-dcdti-ocio-plt-shared-platform`** | Security Group | `ocio` / `plt` | Azure (`shared`) | `Contributor` on `rg-dcdti-{lab_owner}-ocio-plt-*` | None | Platform Owner (`division: ocio` / `sub_org: plt`) |
| **`pim-dcdti-ocio-plt-prod-admin`** | PIM Group | `ocio` / `plt` | Azure (`prod`) | JIT `Virtual Machine Administrator Login` + Run Command on the asset tracker VMs | None | Scoped Responder (`ag-*-ocio-plt-prod-high`) |
| **`id-dcdti-{lab_owner}-ocio-plt-shared-iac-oidc`** | Managed Identity | `ocio` / `plt` | Azure (`shared`) | `Contributor` + `User Access Administrator` on the lab subscription (GitLab OIDC, `main` only) | None | CI/CD Deploy Identity (asset tracker) |
| **`id-dcdti-{lab_owner}-ocio-plt-prod-web-vm`** | Managed Identity | `ocio` / `plt` | Azure (`prod`) | Over-scoped `Contributor` on `rg-dcdti-{lab_owner}-ocio-plt-*` when `enable_cspm_misconfigs` *(CNAPP attack path: exposed VM → identity that can modify the SQL VM)*; `Reader` otherwise | None | Monitored Non-Human Workload Identity |
| **`rule-cortex-xsiam-listen`** | Event Hub SAS Authorization Rule (Listen-only) | `ocio` / `cso` | Azure (`shared`) | `Listen` on `evhns-dcdti-{lab_owner}-xsiam-{suffix}`; its connection string is entered in the XSIAM Event Hub collector and never committed to source | None | Cortex XSIAM Event Hub Ingestion Credential |

---

## 5. Multi-Cloud Application Portfolio Mapping

| Portfolio Attribute | Application 1 (Azure Flagship Deep-Dive) | Application 2 (AWS / GCP Multi-Cloud Companion) | Application 3 (Azure Windows / IaaS) | Application 4 (AWS Department Social) |
| :--- | :--- | :--- | :--- | :--- |
| **Canonical `app` Slug** | **`bgi-citizen-portal`** | **`bpi-adhesive-ledger`** | **`ocio-asset-tracker`** | **`dcdti-roll-call`** |
| **Display Name** | BGI Citizen Self-Service Portal | BPI Municipal Adhesive & Supply Ledger API | OCIO Enterprise IT Asset Tracker | Roll Call: the Department's social feed |
| **Owning `division` / `sub_org`** *(all `org: dcdti`)* | `division: bgi` / `sub_org: cpe` | `division: bpi` / `sub_org: sle` | `division: ocio` / `sub_org: plt` | `division: os` / `sub_org: opa` (department level) |
| **Cloud Provider Anchor** | **Microsoft Azure** (AKS, ACR, Azure Blob Storage, Event Hub) | **AWS** (EKS, ECR, S3, RDS) & **GCP** (GKE / BigQuery / GCS analytics mirror) | **Microsoft Azure** (Windows Server 2022 VMs: IIS web tier + SQL Server 2022) | **AWS** (EKS, ECR, ALB; CodeCommit + CodePipeline + CodeBuild) |
| **Business Function** | Public citizens file Form 27B/6 duct-tape requisitions, purchase red-tape bypass stamps, and upload pothole permits | Internal municipal warehouses and dispatch crews track adhesive inventory, vendor contracts, and bulk shipments via REST API | Agency staff check out, assign and retire laptops, kiosks, servers and software licences; OCIO tracks the hardware estate, including the 1998 middleware server nobody may reboot | Citizens and staff post "strips", stick (like) them and follow constituents on the Department's official public social network |
| **Upstream Open-Source Baseline** | **OWASP Juice Shop** (`v20.5.x` — Node.js 24, Express, TypeScript, Angular 22) | **OWASP crAPI** or **FastAPI / OpenAPI 3.1 Microservice** | **Purpose-built, deliberately vulnerable** ASP.NET Web Forms app (.NET Framework 4.8, SQL Server), in the spirit of OWASP WebGoat.NET | **Unguard** (Dynatrace, Apache 2.0, `v0.26.0` pinned by commit): polyglot microservices; only the Next.js frontend is rebranded |
| **Kubernetes Namespaces** | `bgi-citizen-portal-dev`, `bgi-citizen-portal-stage`, `bgi-citizen-portal-prod` (on AKS) | `bpi-adhesive-ledger-dev`, `bpi-adhesive-ledger-stage`, `bpi-adhesive-ledger-prod` (on EKS / GKE) | None: IaaS VMs (`vm-dcdti-{lab_owner}-ocio-web`, `vm-dcdti-{lab_owner}-ocio-sql`), single `prod` environment | `unguard` on EKS (`eks-dcdti-{lab_owner}-roll-call`), single `prod` environment |
| **DSPM Data Stores** | Per-env Azure Blob Storage (`stbgicpe{env}{suffix}` / `bgi-citizen-filings`) | Per-env AWS S3 (`dcdti-{lab_owner}-bpi-sle-{env}`) & GCP GCS buckets with synthetic vendor ACH/EIN fixtures | SQL Server database `AssetTracker` on the SQL VM, with synthetic assignee records and licence keys | In-cluster MariaDB (memberships, likes, user accounts), Redis (posts), H2 (bios), payment-service card data: all synthetic |
| **XSIAM Raw Log Dataset** | `bgi_citizen_portal_raw` (`vendor="bgi"`, `product="citizen_portal"`) | `bpi_adhesive_ledger_raw` (`vendor="bpi"`, `product="adhesive_ledger"`) | Cortex XDR agent telemetry (Windows endpoints); IIS W3C logs deferred, like portal app logs | EKS control-plane logs, VPC flow logs and CloudTrail via Cortex AWS onboarding; app logs deferred |
| **Prisma → Cortex Bridging Use Case** | Compare Azure CSPM rules, AKS Defender vs. Cortex XDR K8s Agent, and Node/Angular AppSec PR scanning | Compare multi-cloud AWS/GCP IAM effective-permissions, API security discovery, and S3/GCS DSPM parity | Compare VM vulnerability and posture findings (open RDP, unpatched OS, over-scoped VM identity) and Windows endpoint protection | Compare EKS/IAM posture, CI/CD security on an AWS-native pipeline (CodeCommit/CodeBuild), container image and runtime findings across Java/.NET/Node/PHP/Go/Python services |

---

## 6. Detailed Engineering & Resource Mapping: `bgi-citizen-portal` (`division:bgi` / `sub_org:cpe` on Azure)

### 6.1 Source Repository, Build & CI/CD Promotion Coordinates

| Engineering Artifact | Canonical Value / Path | Notes & Multi-Operator Operational Convention |
| :--- | :--- | :--- |
| **Monorepo Slug** | `dcdti-bgi-citizen-portal` | Houses upstream submodule, BGI overlay, Azure Terraform IaC, Kustomize overlays, and DSPM/XSIAM scripts |
| **Upstream Submodule Path** | `upstream/juice-shop` | Tracks `https://github.com/juice-shop/juice-shop.git` (`master` or pinned `v20.5.x` tag); zero local file edits |
| **Branding Config Overlay** | `overlays/bgi-portal/config/bgi-portal.yml` | Copied to `/juice-shop/config/bgi-portal.yml`; activated at runtime via `NODE_ENV=bgi-portal` |
| **Static Graphic Overlays** | `overlays/bgi-portal/assets/{bgi-seal.png, bgi-favicon.ico}` | Baked into `/juice-shop/frontend/dist/frontend/assets/public/...` at build time |
| **Container Build Definition** | `Dockerfile.bgi` | Stage 1: `node:24`; Stage 2: `gcr.io/distroless/nodejs24-debian13` (`USER 65532`, `--build-arg LAB_OWNER`) |
| **ACR Image Coordinate** | `acrdcdtibgi{suffix}.azurecr.io/bgi/cpe/bgi-citizen-portal` | Tagged with immutable Git SHA (`sha-{short_sha}`) and promoted across Kustomize overlays |
| **SBOM Output Path** | `dist/sbom/bgi-citizen-portal-cyclonedx.json` | CycloneDX JSON generated during CI build for Cortex Cloud / Prisma Cloud SCA ingestion |
| **Pipeline Auth Identity** | `id-dcdti-{lab_owner}-bgi-cpe-shared-cicd-oidc` | Microsoft Entra Workload ID Federation (OIDC) with zero static client secrets |

### 6.2 Multi-Operator Azure & Kubernetes Resource Inventory (`shared`, `dev`, `stage`, `prod`)

| Tier | Component Type | Canonical Multi-Operator Name Pattern | Applied Core Six Tags (`org` / `division` / `sub_org` / `env` / `criticality` / `lab_owner`) | Purpose & Configuration Record |
| :--- | :--- | :--- | :--- | :--- |
| **Shared** | Application Resource Group | `rg-dcdti-{lab_owner}-bgi-cpe-{region}` | `dcdti` / `bgi` / `cpe` / `prod` / `high` / `{lab_owner}` | Logical ARM container per deployer (carries `lab_owner_email` & `lab_ttl_date`) |
| **Shared** | Virtual Network & AKS Subnet | `vnet-dcdti-{lab_owner}-bgi-cpe` (`10.42.0.0/16`) / `snet-aks-workloads` | `dcdti` / `bgi` / `cpe` / `prod` / `high` / `{lab_owner}` | Hosts AKS Azure CNI + Cilium pod/node networking |
| **Shared** | Container Registry (ACR) | `acrdcdtibgi{suffix}` | `dcdti` / `bgi` / `cpe` / `prod` / `high` / `{lab_owner}` | `Standard` SKU (`17` chars); `admin_enabled` toggled by `var.enable_cspm_misconfigs` |
| **Shared** | AKS Cluster & Node Pool | `aks-dcdti-{lab_owner}-bgi` (DNS: `bgi-{lab_owner}`) / `systempool` | `dcdti` / `bgi` / `cpe` / `prod` / `high` / `{lab_owner}` | OIDC Issuer + Workload Identity; Azure CNI + Cilium; VMSS `tags` & `node_labels` synced |
| **Shared** | Event Hub Namespace & Hub | `evhns-dcdti-{lab_owner}-xsiam-{suffix}` / `evh-xsiam-cloud-logs` | `dcdti` / `ocio` / `cso` / `prod` / `high` / `{lab_owner}` | `4` partitions, consumer group `cg-cortex-xsiam`; receives AKS audit and Blob data-plane logs; XSIAM reads via listen-only SAS connection string (`rule-cortex-xsiam-listen`); `app = bgi-citizen-portal`, `component = xsiam-telemetry`, `data_class = audit-telemetry` |
| **Shared** | XSIAM Checkpoint Storage Account | `stdcdtixsiam{suffix}` | `dcdti` / `ocio` / `cso` / `prod` / `high` / `{lab_owner}` | Consumer-offset checkpoints for the XSIAM Event Hub collector (optional); `app = bgi-citizen-portal`, `component = xsiam-telemetry`, `data_class = audit-telemetry` |
| **Shared** | Azure Policy Assignments | `audit-tag-{org\|division\|sub_org\|env\|criticality\|lab_owner}` | N/A (RG Policy Assignment) | Audits all 6 required tags on `rg-dcdti-{lab_owner}-bgi-cpe-{region}` (`enforce = false`) |
| **Shared** | Logging K8s Namespace | `xsiam-logging` (`DaemonSet/fluent-bit-xsiam`) | `dcdti` / `ocio` / `cso` / `prod` / `high` / `{lab_owner}` | Tails `*bgi-citizen-portal*.log`, lifts all 5 pod labels, posts `json_lines` to XSIAM HTTP Collector |
| **Dev** | AKS Namespace & Workload | `bgi-citizen-portal-dev` (`deploy/bgi-citizen-portal`) | `dcdti` / `bgi` / `cpe` / `dev` / `low` / `{lab_owner}` | Public LoadBalancer + over-scoped Workload Identity / Secret for CNAPP toxic-combo attack path |
| **Dev** | Azure Storage Account & Blob | `stbgicpedev{suffix}` / `bgi-citizen-filings` | `dcdti` / `bgi` / `cpe` / `dev` / `low` / `{lab_owner}` | `allow_nested_items_to_be_public = true` when misconfigs enabled; seeded with 15-row DSPM fixtures |
| **Stage** | AKS Namespace & Workload | `bgi-citizen-portal-stage` (`deploy/bgi-citizen-portal`) | `dcdti` / `bgi` / `cpe` / `stage` / `medium` / `{lab_owner}` | Internal `ClusterIP` pre-production target (production-equivalent pod spec) |
| **Stage** | Azure Storage Account & Blob | `stbgicpestage{suffix}` / `bgi-citizen-filings` | `dcdti` / `bgi` / `cpe` / `stage` / `medium` / `{lab_owner}` | `allow_nested_items_to_be_public = false`; seeded with 75-row DSPM fixtures |
| **Prod** | AKS Namespace & Workload | `bgi-citizen-portal-prod` (`deploy/bgi-citizen-portal`, 2 replicas) | `dcdti` / `bgi` / `cpe` / `prod` / `high` / `{lab_owner}` | Hardened pod securityContext + Cilium `NetworkPolicy` restricting egress & East-West traffic |
| **Prod** | Azure Storage Account & Blob | `stbgicpeprod{suffix}` / `bgi-citizen-filings` | `dcdti` / `bgi` / `cpe` / `prod` / `high` / `{lab_owner}` | `allow_nested_items_to_be_public = false`; seeded with 250-row DSPM fixtures |

### 6.3 Environment Security Posture Gradient (`dev` vs. `stage` vs. `prod`)

| Security Control Dimension | `bgi-citizen-portal-dev` (`low`) | `bgi-citizen-portal-stage` (`medium`) | `bgi-citizen-portal-prod` (`high`) |
| :--- | :--- | :--- | :--- |
| **Replica Count** | `1` | `1` | `2` (High Availability) |
| **Pod `runAsNonRoot` / `runAsUser`** | Unset in K8s spec *(triggers K8s CSPM finding)* | `runAsNonRoot: true`, `runAsUser: 65532` | `runAsNonRoot: true`, `runAsUser: 65532` |
| **Root Filesystem (`readOnlyRootFilesystem`)** | `false` (writable container layer) | `true` (`emptyDir` for `/juice-shop/logs` & `data`) | `true` (`emptyDir` for `/juice-shop/logs` & `data`) |
| **Capabilities & Privilege Escalation** | Default runtime capabilities | `allowPrivilegeEscalation: false`, `drop: ["ALL"]` | `allowPrivilegeEscalation: false`, `drop: ["ALL"]` |
| **Cilium `NetworkPolicy`** | None (unrestricted Pod egress & East-West traffic) | Default-deny East-West ingress | Strict ingress + restricted egress (DNS/HTTPS only) |
| **Cloud Storage Credential Exposure** | Over-scoped Workload Identity + mounted K8s `Secret` (`stbgicpedev*`) | Scoped Workload Identity (`stbgicpestage*` read-only) | Least-privilege Workload Identity; zero static secrets |
| **Storage Public Blob Setting** | `allow_nested_items_to_be_public = true` *(toggleable)* | `false` | `false` |

### 6.4 Telemetry, Lookup Schema & DSPM Fixture Reference Matrix (`bgi-citizen-portal`)

| Artifact / Telemetry Stream | Exact Path, Pattern, or Source | Volume per Env | Ingestion Pipeline | Cortex XSIAM / Cortex Cloud Target | Multi-Operator Taxonomy Join / Field Location |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **DSPM CSV / JSON / SQLite Fixtures** | `filings/*.csv`, `exports/*.json`, `backups/*.sqlite` | `15` / `75` / `250` rows | Cloud DSPM Scanner | Cortex Cloud (and scoped Prisma Cloud DSPM) | Storage Account ARM `tags` + Blob Index `tags` (`org`, `division`, `sub_org`, `env`, `criticality`, `lab_owner`) |
| **DSPM CUI-Marked Fixture** | `memos/bgi-safety-memo-2019-02-99haz.md` (`CUI//PROPIN//FEDCON`, simulated) | `1` file (`dev` only; copy also served at portal `/ftp`) | Cloud DSPM Scanner (custom CUI classifier) | Cortex Cloud (and scoped Prisma Cloud DSPM): expected class `cui-synthetic` | Storage Account ARM `tags` + Blob Index `tags`, with `data_class = internal` deliberately under-declared |
| **DSPM Clean Control File** | `public-forms/omb-form-00-duct-blank-instructions.txt` | `1` file (zero PII) | Cloud DSPM Scanner | False-positive verification baseline | Storage Account ARM `tags` + Blob Index `tags` |
| **Portal Container Logs** | `/var/log/containers/*bgi-citizen-portal*.log` | Real-time | Fluent Bit → HTTPS `/logs/v1/event` | **`bgi_citizen_portal_raw`** (custom XDM rule) | Top-level JSON fields: `lab_owner`, `org`, `division`, `sub_org`, `env`, `criticality` |
| **AKS Kubernetes Audit Logs** | `kube-audit-admin`, `guard` | Real-time | Diagnostic Setting → Event Hub | **`msft_azure_aks_raw`** (native XDM rule) | XQL `join` on `aks-dcdti-{lab_owner}-bgi/{k8s_ns}` → `bgi_taxonomy_lookup.resource_key` |
| **Blob Data-Plane Access Logs** | `StorageRead`, `StorageWrite`, `StorageDelete` | Real-time | Diagnostic Setting → Event Hub | Azure Storage raw / Cloud Audit | XQL `join` on `stbgicpe{env}{suffix}` → `bgi_taxonomy_lookup.resource_key` |

---

## 7. Detailed Engineering & Resource Mapping: `ocio-asset-tracker` (`division:ocio` / `sub_org:plt` on Azure)

The agency's IT asset register, run by Cloud Platform Foundation. Where the BGI portal is the modern containerized workload, the asset tracker is deliberately the legacy one: a .NET Framework Web Forms application on Windows Server VMs, deployed the way agencies still deploy line-of-business apps. It gives the lab Windows endpoints for Cortex XDR, VM posture findings, and a SQL Server data store.

### 7.1 Source Repository, Build & Deployment Coordinates

| Engineering Artifact | Canonical Value / Path | Notes & Multi-Operator Operational Convention |
| :--- | :--- | :--- |
| **Repository** | GitLab `dcdti-ocio-cloud-platform-foundation/ocio-asset-tracker` | Houses the app, Azure Terraform IaC, SQL seed data, and deploy scripts |
| **Application** | `app/` (Web Forms pages, `App_Code/`, master page, DCDTI palette and seal) | Original code, no upstream. Classic WebGoat.NET was evaluated and dropped: it targets .NET 3.5 on Mono with MySQL/SQLite only. Pages compile on first request (C# 5, the .NET 4.8 built-in compiler), so there is no build step or NuGet dependency |
| **Database Seed** | `db/seed/01-schema.sql`, `db/seed/02-seed.sql` | `02-seed.sql` is generated by `scripts/gen-seed.py` (deterministic); CI fails if they drift. Fictitious data (§7.4) |
| **Deploy** | `infra/terraform/deploy.tf`: Azure managed Run Command executes `scripts/deploy-sql.ps1` (SQL VM) then `scripts/deploy-web.ps1` (web VM) | Terraform embeds `app/` and `db/seed/` in the scripts, so `terraform apply` deploys infrastructure, database and app in one step. The SQL password reaches the VMs as a protected parameter. Re-running the SQL script recreates the database from the seed. No Windows CI runners and no inbound RDP/WinRM from CI |
| **SBOM** | *Not applicable yet* | The app has no third-party packages; the Windows Server and SQL Server images are covered by Cortex VM scanning |
| **Pipeline Auth Identity** | `id-dcdti-{lab_owner}-ocio-plt-shared-iac-oidc` | GitLab OIDC federation (`main` only), same pattern as the BGI portal; zero static client secrets |

### 7.2 Azure Resource Inventory (`shared`, `prod`)

| Tier | Component Type | Canonical Multi-Operator Name Pattern | Applied Core Six Tags (`org` / `division` / `sub_org` / `env` / `criticality` / `lab_owner`) | `component` | Purpose & Configuration Record |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Shared** | Application Resource Group | `rg-dcdti-{lab_owner}-ocio-plt-{region}` | `dcdti` / `ocio` / `plt` / `prod` / `high` / `{lab_owner}` | `platform` | Logical ARM container per deployer (carries `lab_owner_email` & `lab_ttl_date`) |
| **Shared** | Virtual Network & Subnets | `vnet-dcdti-{lab_owner}-ocio-plt` (`10.43.0.0/16`) / `snet-web` (`10.43.1.0/24`), `snet-data` (`10.43.2.0/24`) | `dcdti` / `ocio` / `plt` / `prod` / `high` / `{lab_owner}` | `platform` | Separate from the BGI VNet (`10.42.0.0/16`) so the two apps stay isolated |
| **Shared** | Network Security Groups | `nsg-dcdti-{lab_owner}-ocio-web` / `nsg-dcdti-{lab_owner}-ocio-data` | `dcdti` / `ocio` / `plt` / `prod` / `high` / `{lab_owner}` | `platform` | Web: HTTP from the operator's IP (and RDP when misconfigs are on); data: SQL `1433` from `snet-web` only |
| **Shared** | Azure Policy Assignments | `audit-tag-{org\|division\|sub_org\|env\|criticality\|lab_owner}` | N/A (RG Policy Assignment) | N/A | Audits all 6 required tags on the asset tracker RG (`enforce = false`) |
| **Prod** | Web VM & Public IP | `vm-dcdti-{lab_owner}-ocio-web` (computer name `ASTWEB01`) / `pip-dcdti-{lab_owner}-ocio-web` | `dcdti` / `ocio` / `plt` / `prod` / `high` / `{lab_owner}` | `compute` | Windows Server 2022 Datacenter: Azure Edition, IIS + .NET Framework 4.8; user-assigned identity `id-dcdti-{lab_owner}-ocio-plt-prod-web-vm` |
| **Prod** | SQL VM | `vm-dcdti-{lab_owner}-ocio-sql` (computer name `ASTSQL01`) | `dcdti` / `ocio` / `plt` / `prod` / `high` / `{lab_owner}` | `data-store` | SQL Server 2022 Developer on Windows Server 2022; no public IP; database `AssetTracker`; `data_class = internal` |
| **Prod** | Web VM Managed Identity | `id-dcdti-{lab_owner}-ocio-plt-prod-web-vm` | `dcdti` / `ocio` / `plt` / `prod` / `high` / `{lab_owner}` | `identity` | Over-scoped `Contributor` on the RG when misconfigs are on (§4.2) |

Both VMs carry `app = ocio-asset-tracker` and a Yor `yor_trace`. There is no Event Hub: Azure control-plane logs arrive through the Cortex Azure onboarding, and endpoint telemetry through the Cortex XDR agent.

### 7.3 Security Posture (single `prod` environment, `enable_cspm_misconfigs` toggle)

The asset tracker has one environment, so instead of a dev → prod gradient it has a legacy posture (default) and a hardened posture, switched by `enable_cspm_misconfigs`.

| Security Control Dimension | Legacy posture (`enable_cspm_misconfigs = true`, default) | Hardened posture (`false`) |
| :--- | :--- | :--- |
| **RDP (`3389`)** | Open on the web VM to the operator's IP *(CSPM finding)* | Closed; administration through Azure Run Command only |
| **Web Transport** | HTTP only, no TLS | HTTP to the operator's IP; TLS is a later phase |
| **OS Patching** | Automatic updates off (`patch_mode = Manual`) *(vulnerability findings accumulate)* | `AutomaticByPlatform` |
| **SQL Authentication** | Mixed mode; the app uses the `assettracker` SQL login, which is `sysadmin`, with its password in plaintext `web.config` *(secret-in-config finding)* | Same today; a least-privilege login and an encrypted connection are a later phase |
| **Web VM Identity** | `Contributor` on the RG *(attack path: internet-exposed VM → identity that can modify the SQL VM)* | `Reader` on the RG |
| **ASP.NET Error Detail** | `debug="true"`, `customErrors="Off"`, `trace.axd` reachable remotely, detailed IIS errors | `debug="false"`, `customErrors="RemoteOnly"`, tracing off |
| **Disk Encryption** | Platform-managed keys (encryption at host is a separate `encryption_at_host` switch: the subscription needs the `EncryptionAtHost` feature) | Same |

*Corporate tenant note:* tenant policies may deny public RDP or require encryption at host. When a policy blocks a legacy setting, the hardened value is used and the finding is demonstrated another way, as with the BGI portal's public-blob setting.

**Application weaknesses (both postures).** The app is vulnerable on purpose, like the portal's Juice Shop: SQL injection in the sign-in form (authentication bypass) and in asset search (`UNION` dumps licence keys and password hashes); database errors shown to the user; stored XSS in asset notes; any asset opened by id; an anonymous licence export at `/Export.ashx` with full keys; an admin page authorized only by the client-side `AT_Role` cookie; unsalted MD5 password hashes. Demo accounts are listed in the repository README.

### 7.4 Telemetry & DSPM Data Reference (`ocio-asset-tracker`)

| Artifact / Telemetry Stream | Source | Volume | Ingestion | Cortex Target | Taxonomy Join |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Asset Register** | `AssetTracker.dbo.Assets` | `200` rows (laptops, desktops, monitors, phones, tablets, printers, network gear, servers) | Seeded by `db/seed/*.sql` | Application data | VM ARM `tags` |
| **Assignments** | `AssetTracker.dbo.Assignments` | `166` rows, assigning assets to `53` employees (the 16 sandbox personas plus generated staff, mail on `dcdti.example`) | Seeded | Cortex Cloud DSPM *(coverage of SQL Server on IaaS VMs to be confirmed)* | VM ARM `tags` (`data_class = internal`) |
| **Software Licences** | `AssetTracker.dbo.SoftwareLicenses` | `40` rows with synthetic licence keys in plain text | Seeded | DSPM / secret classifiers: sensitive, under-declared as `internal` | VM ARM `tags` |
| **Windows Endpoint Telemetry** | Both VMs | Real-time | Cortex XDR agent | Cortex XSIAM / XDR endpoint datasets | XDR endpoint tags `org`, `division`, `sub_org`, `env`, `lab_owner` |
| **IIS Access Logs** | `C:\inetpub\logs\LogFiles\W3SVC*` | Real-time | *Deferred* (app-level logs, like the portal's) | — | — |
| **Azure Control Plane** | Activity Log | Real-time | Cortex Azure onboarding | Cortex Cloud / XSIAM | Resource ARM `tags` |

---

## 8. Detailed Engineering & Resource Mapping: `dcdti-roll-call` (`division:os` / `sub_org:opa` on AWS)

Roll Call is the Department's official public social feed ("Every voice, firmly attached"), run at department level by the Office of Public Affairs in the Office of the Secretary. It is the lab's AWS workload and deliberately uses a different toolchain from Apps 1 and 3: source in **AWS CodeCommit**, CI/CD in **CodePipeline + CodeBuild**, workload on **EKS**. That gives Cortex a second VCS and pipeline to discover, and a polyglot microservice estate (Java, .NET, Node.js, PHP, Go, Python) for image and runtime findings.

### 8.1 Source Repository, Build & Deployment Coordinates

| Engineering Artifact | Canonical Value / Path | Notes & Multi-Operator Operational Convention |
| :--- | :--- | :--- |
| **Repository** | CodeCommit `dcdti-roll-call` (one per account and region); source of truth in the monorepo folder `dcdti-roll-call/` | `scripts/push-to-codecommit.sh` publishes the folder as the repository root; every push to `main` starts the pipeline (EventBridge rule) |
| **Git Credential** | Secrets Manager `dcdti/{lab_owner}/roll-call/codecommit-https` | IAM service-specific credential for HTTPS Git, generated by `scripts/bootstrap-aws.sh` for the push user `dcdti-{lab_owner}-roll-call-git`, which can only `GitPull`/`GitPush` this repository. Never printed; rotate with `ROTATE_GIT_CREDENTIAL=1` |
| **Pipeline** | CodePipeline V2 `dcdti-{lab_owner}-roll-call` (`ci/pipeline.yaml`, CloudFormation stack `dcdti-{lab_owner}-roll-call-pipeline`) | Source → Plan (fmt, validate, `terraform test` with mocked AWS, overlay fit, plan) → manual approval → Apply (the approved plan file) → Deploy. Destroy is a separate, manually started CodeBuild project |
| **Upstream Baseline** | Unguard, commit `0620b52a` (`v0.26.0`), pinned in `upstream.env` | Cloned at build time, never vendored. Chart from the same commit; all images from `ghcr.io/dynatrace-oss/unguard` except the frontend |
| **Branding** | `overlays/roll-call/` (`apply.py` + `assets/`) | Logo, icons and favicon plus 38 exact-match text edits on the Next.js frontend; any edit that no longer matches fails the build. Rebuilt image in ECR `dcdti-{lab_owner}/roll-call-frontend`, tagged `0.26.0-rc-{commit}` |
| **Terraform State** | S3 `dcdti-tfstate-{account}-{region}`, key `dcdti-roll-call/{lab_owner}/terraform.tfstate` | Versioned, encrypted, private; S3-native locking |
| **Region** | Any region with EKS and CodeCommit; default `us-east-2` | The pipeline runs in the bootstrapped region and passes it to Terraform |
| **Pipeline Auth Identity** | IAM role `dcdti-{lab_owner}-roll-call-codebuild` | CodeBuild service role with a scoped inline policy (§8.3); no static keys. Becomes EKS cluster admin as the cluster creator |

### 8.2 AWS & Kubernetes Resource Inventory (single `prod` environment)

| Resource | Name | `component` |
| :--- | :--- | :--- |
| VPC, 2 public subnets, IGW, flow logs | `vpc-dcdti-{lab_owner}-roll-call` | `platform` |
| EKS cluster (API auth mode, control-plane logs) | `eks-dcdti-{lab_owner}-roll-call` | `cluster` |
| Managed node group (2× t3.large, AL2023) | `ng-dcdti-{lab_owner}-roll-call` | `cluster` |
| IAM roles: cluster, node, LB controller (Pod Identity), flow logs | `dcdti-{lab_owner}-roll-call-*` | `identity` |
| ECR repository | `dcdti-{lab_owner}/roll-call-frontend` | `registry` |
| Application Load Balancer (created by the LB controller) | `alb-dcdti-{lab_owner}-roll-call` | `ingress` |
| MariaDB root password | Secrets Manager `dcdti/{lab_owner}/roll-call/mariadb-root` | `data-store` |
| CodeCommit, CodePipeline, CodeBuild, Parameter Store knobs | stack `dcdti-{lab_owner}-roll-call-pipeline` | `pipeline` |
| Kubernetes namespace `unguard`: 12 deployments, user-simulator CronJob, MariaDB StatefulSet | Helm releases `unguard`, `unguard-mariadb` | `workload` / `data-store` (labels) |

AWS resources take the taxonomy tags from the provider's `default_tags`; the ALB through the controller's `defaultTags`; Kubernetes objects carry them as labels (no `lab_owner_email`).

### 8.3 Security Posture (deliberate findings)

| Area | Setting | Finding it produces |
| :--- | :--- | :--- |
| CI/CD identity | CodeBuild role: unrestricted `ec2:*` / `eks:*`; IAM fenced to `dcdti-{lab_owner}-roll-call-*` names and a fixed attach list (no `AdministratorAccess`, which the lab SCP denies) | Broad pipeline role; can rewrite its own customer-managed policies |
| EKS API | Public endpoint open to `0.0.0.0/0` (CodeBuild has no fixed egress IP) | Publicly reachable control plane |
| Nodes | Public subnets with public IPs, no NAT | Internet-exposed worker nodes |
| Ingress | Internet-facing ALB, HTTP only, `inbound-cidrs` = operator ranges | No TLS on a public listener |
| Database | In-cluster MariaDB, no TLS, no persistence, legacy Bitnami image | Outdated image, unencrypted data in transit |
| Git access | Long-lived IAM user credential (required for CodeCommit HTTPS Git), scoped to one repository | Long-lived credential on an IAM user |
| Application | Unguard: JWT key confusion, SSRF, SQL injection in five services, vulnerable jackson-databind, card data in payment-service | AppSec, image and runtime detections |

Optional demo traffic: the user simulator is always on; the malicious load generator (CMD/JNDI/SQL injection) is off by default (`maliciousLoadGenerator.enabled`).

### 8.4 Telemetry & DSPM Data Reference (`dcdti-roll-call`)

| Source | Location | Collector | Notes |
| :--- | :--- | :--- | :--- |
| EKS control plane | CloudWatch `/aws/eks/eks-dcdti-{lab_owner}-roll-call/cluster` (api, audit, authenticator) | Cortex AWS onboarding | 14-day retention |
| VPC flow logs | CloudWatch `/dcdti/{lab_owner}/roll-call/vpc-flow` | Cortex AWS onboarding | All traffic |
| Pipeline | CloudWatch `/dcdti/{lab_owner}/roll-call/codebuild`; CloudTrail (CodeCommit Git push/pull, CodePipeline approvals) | Cortex AWS onboarding / CI/CD discovery | |
| Application data | MariaDB, Redis, H2 inside the cluster | Cortex Cloud (Kubernetes) *(DSPM coverage of in-cluster databases to be confirmed)* | Synthetic users from registration and the user simulator; synthetic card numbers in payment-service |
| Workload runtime | EKS nodes (SSM-managed) | Cortex XDR Kubernetes agent *(to be installed)* | |

---

## 9. Revision `1.3` Change Record & Rollout (DRAFT)

**Status:** draft. Deployed resources still carry the `1.2` tags until each step below is done; until then, both forms may appear in Cortex.

### 9.1 What changes

| Item | Revision `1.2` | Revision `1.3` |
| :--- | :--- | :--- |
| Department anchor | none on resources (`agency: dcdti` in the directory only) | `org: dcdti` on every resource, identity and event |
| Bureau / office key | `org` (`bgi`, `bpi`, `ocio`; `dcdti` for the department level) | `division` (`os`, `bgi`, `bpi`, `ocio`) |
| Unit key | `sub_org` (`cpe`, `rpo`, ...; `hq`) | `sub_org`, same codes, unique Department-wide (`cpe`, `rpo`, ...; `opa` for the Office of Public Affairs) |
| Value map | `bgi`/`cpe`, `bgi`/`rpo`, `bgi`/`oao`, `bpi`/`sle`, `bpi`/`fdo`, `ocio`/`cso`, `ocio`/`plt`, `dcdti`/`hq` | `bgi`/`cpe`, `bgi`/`rpo`, `bgi`/`oao`, `bpi`/`sle`, `bpi`/`fdo`, `ocio`/`cso`, `ocio`/`plt`, `os`/`opa`: only the department-level unit changes (`dcdti`/`hq` becomes `os`/`opa`) |
| Directory attributes | `company` = agency, `department` = org, `division` = sub_org | `company` = org, `division` = division, `department` = sub_org; OU path mirrors all three |
| New optional tag | n/a | `owned_by` = owning `sub_org` (§2.2) |
| Names (groups, identities, asset groups, resources) | `grp-dcdti-bgi-cpe-...` | unchanged (§4.1); new division roll-up asset group `ag-{lab_owner}-{division}` |

### 9.2 Where the change lands

1. **Taxonomy Terraform module** (copied into each app): key list, `division` regex, `sub_org` regex (`hq` becomes `opa`), and a check that `division` is the parent of `sub_org`; per-app `locals` pass `division`.
2. **Azure Policy**: add `audit-tag-division` (both Azure apps).
3. **CI / deploy inputs**: GitLab CI variables and Makefiles that pass `org` / `sub_org`; Kubernetes label overlays and Downward API env (`DIVISION`); OCI image `LABEL`s.
4. **Telemetry**: Fluent Bit top-level keys add `division`; the taxonomy lookup dataset adds a `division` column (the BGI `bgi_taxonomy_lookup` name may stay, or become `dcdti_taxonomy_lookup`).
5. **Cortex / Prisma**: asset-group filters move from `org` to `division`; add the division roll-up groups; ask Customer Success for the business unit tree if ASM scoping is wanted.
6. **Identity**: Entra `companyName` / `division` / `department` per §3, `DCDTI_Gov.division` attribute, OU layout, and the `identity/` mapping.
7. **Documentation**: app READMEs, `identity/README.md`, the architecture overview and the BGI charter, which quote `1.2` values.

### 9.3 Rollout order

Each app is a tag-only update: its plan must show in-place tag changes and no replacement. Roll out one app at a time and check its plan before applying.

1. Taxonomy module and spec (this revision).
2. `dcdti-roll-call` (AWS): smallest, single environment.
3. `ocio-asset-tracker` (Azure).
4. `bgi-citizen-portal` (Azure): three environments plus DSPM fixtures and telemetry keys.
5. Cortex asset groups and XSIAM lookup dataset.
6. Directory attributes and OU layout.
7. Optional, separate: GitLab group restructure (`dcdti/bgi/cpe/...`).
