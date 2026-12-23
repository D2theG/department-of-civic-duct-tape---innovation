# DCDTI directory: sandbox users mapped to the org chart

The lab's Entra ID tenant is a Microsoft 365 E5 developer sandbox. Its
pre-staged users keep their names, UPNs and e-mail addresses; their title,
department, division, company and manager are rewritten to place them in the
Department of Civic Duct Tape & Innovation (DCDTI-STD-001 §1 and §3).

| File | What it is |
|---|---|
| [`dcdti-user-mapping.csv`](dcdti-user-mapping.csv) | The mapping: one row per user. Edit this to move someone. |
| [`Set-DcdtiUserMapping.ps1`](Set-DcdtiUserMapping.ps1) | Applies the CSV through Microsoft Graph. |
| [`../users_12_22_2026 11_27_36 PM.csv`](<../users_12_22_2026 11_27_36 PM.csv>) | The original tenant export (before). |

## How the directory carries the taxonomy (§3)

| Entra ID property | Holds | Values |
|---|---|---|
| `companyName` | agency | `dcdti` |
| `department` | `org` | `bgi`, `bpi`, `ocio`; `dcdti` for the Secretary and any Secretary's staff (stands in for an Office of the Secretary) |
| `employeeOrgData.division` | `sub_org` | `cpe`, `rpo`, `oao`, `sle`, `fdo`, `cso`, `plt`; empty for bureau heads |
| `employeeType` | identity class | `simulated-persona`, or `real-lab-operator` for the lab admin account |
| `jobTitle` | title | readable |
| `manager` | reporting line | see the chart below |

The codes stay lowercase so they match cloud tags, Kubernetes labels and XQL
exactly. The org chart below gives the full names.

## Org chart

```mermaid
flowchart TD
  PF["Patti Fernandez<br/>Secretary of Civic Duct Tape & Innovation"]

  PF --> MG["Miriam Graham<br/>Director, Bureau of Good Intentions (bgi)"]
  PF --> LG["Lee Gu<br/>Director, Bureau of Provisional Infrastructure (bpi)"]
  PF --> NW["Nestor Wilke<br/>Chief Tape Officer (ocio)"]

  MG --> LH["Lidia Holloway<br/>Chief, Citizen Portal Engineering (cpe)"]
  LH --> JL["Johanna Lorenz<br/>Lead Portal Engineer ★"]
  LH --> JS["Joni Sherman<br/>AppSec & QA Engineer ★"]
  LH --> GA["Grady Archie<br/>Portal UX Designer"]
  MG --> AV["Adele Vance<br/>Chief, Requisition & Permit Operations (rpo)"]
  AV --> LR["Lynne Robbins<br/>Senior Permit Clerk ★"]
  MG --> PG["Pradeep Gupta<br/>Chief Auditor, Office of Adhesive Oversight (oao) ★"]

  LG --> HM["Henrietta Mueller<br/>Principal Ledger API Developer (sle) ★"]
  LG --> IL["Isaiah Langer<br/>Field Dispatch Coordinator (fdo)"]

  NW --> MB["Megan Bowen<br/>Director, Cyber & Sticky Operations (cso)"]
  MB --> AW["Alex Wilber<br/>Lead XSIAM SOC Analyst ★"]
  NW --> DS["Diego Siciliani<br/>Director, Cloud Platform Foundation (plt)"]
  DS --> DG["Lab operator account<br/>(real-lab-operator)"]
```

★ = one of the six demo personas in DCDTI-STD-001 §1.2.

## Demo personas (§1.2)

| Persona role | Sandbox user | `org` / `sub_org` |
|---|---|---|
| Lead Portal Eng | Johanna Lorenz | `bgi` / `cpe` |
| AppSec & QA Eng | Joni Sherman | `bgi` / `cpe` |
| Senior Permit Clerk | Lynne Robbins | `bgi` / `rpo` |
| Bureau Auditor | Pradeep Gupta | `bgi` / `oao` |
| Principal Ledger API Dev | Henrietta Mueller | `bpi` / `sle` |
| Lead XSIAM SOC Analyst | Alex Wilber | `ocio` / `cso` |

Group memberships from §4.2 (`grp-dcdti-…`, `pim-dcdti-…`) are a separate
step and not set by this script.

## GitLab members (no Entra ID federation)

The GitLab groups are on gitlab.com Free, so there is no SSO or SCIM from
Entra ID. Three personas get ordinary gitlab.com accounts instead, signed up
with their sandbox e-mail addresses. The E5 sandbox has Exchange, so
GitLab's confirmation e-mail arrives in the persona's Outlook mailbox, and
their commits carry the same address as their Entra identity, which is how
Cortex ties commits and merge requests to the persona.

| Persona | Suggested username | Role | Project |
|---|---|---|---|
| Johanna Lorenz, Lead Portal Engineer | `jlorenz-dcdti` | Developer | `dcdti-bgi-citizen-portal-engineering/bgi-citizen-portal` |
| Joni Sherman, AppSec & QA Engineer | `jsherman-dcdti` | Developer | `dcdti-bgi-citizen-portal-engineering/bgi-citizen-portal` |
| Henrietta Mueller, Principal Ledger API Developer | `hmueller-dcdti` | Developer | the `bpi` app's project only (not BGI), to show bureau isolation |

- **Developer on a protected `main`:** they push branches and open merge
  requests, but cannot merge to `main`. Azure trusts only `main` pipelines,
  so they cannot reach Azure or run `apply` either; the Maintainer merges.
- **Seats:** a Free top-level group holds at most 5 members, counted per
  top-level group. The BGI group then has the lab operator plus Johanna and
  Joni.
- **Verification:** GitLab may ask a new account to verify (phone or card)
  before its merge request pipelines run on shared runners.
- **Sign-in hygiene:** use one browser profile (or private window) per
  persona so actions land on the right account.

## Apply

From PowerShell 7 or Windows PowerShell 5.1, signed in as a User
Administrator or Global Administrator of the sandbox tenant:

```powershell
Install-Module Microsoft.Graph.Authentication -Scope CurrentUser
Connect-MgGraph -Scopes User.ReadWrite.All
./identity/Set-DcdtiUserMapping.ps1 -WhatIf   # review
./identity/Set-DcdtiUserMapping.ps1           # apply
```

The script looks up every user and manager before changing anything, so a
typo in the CSV stops it with nothing changed. Running it again is safe.
