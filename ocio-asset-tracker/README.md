# OCIO Enterprise IT Asset Tracker (`org:ocio` / `sub_org:plt`, Azure)

App 3 of the DCDTI lab (DCDTI-STD-001 §7): the agency's IT asset register,
run by Cloud Platform Foundation. It is the deliberately legacy workload, an
ASP.NET Web Forms app on Windows Server VMs, next to the containerized BGI
portal. It gives the lab Windows endpoints for Cortex XDR, VM posture findings,
and a SQL Server data store.

**Status:** infrastructure (Terraform), the GitLab-to-Azure trust bootstrap and
the pipeline (`validate` → `plan` → manual `apply`; manual `destroy`). Still to
come: the WebGoat.NET overlay, its build and deploy job, and the SQL seed data.

## What gets deployed

| Resource | Name | Notes |
|---|---|---|
| Resource group | `rg-dcdti-{lab_owner}-ocio-plt-{region}` | `ocio` / `plt` / `prod` / `high`; tag policy in audit mode |
| VNet | `vnet-dcdti-{lab_owner}-ocio-plt` (`10.43.0.0/16`) | `snet-web` `10.43.1.0/24`, `snet-data` `10.43.2.0/24` |
| NSGs | `nsg-dcdti-{lab_owner}-ocio-web` / `-data` | Web: HTTP (and RDP, legacy posture) from `operator_source_ranges` only. Data: SQL `1433` from `snet-web` only. |
| Web VM | `vm-dcdti-{lab_owner}-ocio-web` (`ASTWEB01`) | Windows Server 2022 Azure Edition, IIS + ASP.NET 4.8, public IP, trusted launch |
| SQL VM | `vm-dcdti-{lab_owner}-ocio-sql` (`ASTSQL01`) | SQL Server 2022 Developer, no public IP, mixed-mode auth (SQL IaaS Agent) |
| Web VM identity | `id-dcdti-{lab_owner}-ocio-plt-prod-web-vm` | `Contributor` on the RG in the legacy posture, `Reader` otherwise |

Every taggable resource carries the taxonomy tags, `app = ocio-asset-tracker`,
a `component` (`platform`, `compute`, `identity`, `data-store`) and a Yor
`yor_trace`.

### Posture (`enable_cspm_misconfigs`, DCDTI-STD-001 §7.3)

| | Legacy (`true`, default) | Hardened (`false`) |
|---|---|---|
| RDP to the web VM | Open to `operator_source_ranges` | Closed (Azure Run Command only) |
| OS patching | Manual, automatic updates off | Platform / OS managed |
| Web VM identity | `Contributor` on the RG | `Reader` on the RG |

`encryption_at_host` is a separate variable (default `false`): it needs the
`EncryptionAtHost` feature registered on the subscription.

**Rough cost:** two `Standard_D2s_v5` VMs plus a public IP, about US$8/day
(SQL Server Developer edition has no licence charge). Stop or destroy the VMs
when idle.

## One-time setup (GitLab → Azure)

```bash
LAB_OWNER=jane-doe SUBSCRIPTION_ID=<lab-subscription> scripts/bootstrap-gitlab-oidc.sh
```

This creates `id-dcdti-{lab_owner}-ocio-plt-shared-iac-oidc`, trusts this
project's `main` branch, and grants it Contributor + User Access Administrator.
It prints the CI/CD variables to add (all **Protected**):

| Variable | Value |
|---|---|
| `ARM_CLIENT_ID` / `ARM_TENANT_ID` / `ARM_SUBSCRIPTION_ID` | from the script |
| `LAB_OWNER` | e.g. `jane-doe` |
| `LAB_OWNER_EMAIL` | lab contact (tag) |
| `OPERATOR_SOURCE_RANGES` | e.g. `203.0.113.7/32`: who may reach the web VM |
| `LAB_TTL_DATE` | optional, `YYYY-MM-DD`: the lab subscription's expiry |

Terraform state is GitLab-managed (`ocio-plt-{lab_owner}`).
`scripts/cleanup-bootstrap.sh` undoes the bootstrap.

## Local use

```bash
make tf-init tf-plan tf-apply      # OPERATOR_SOURCE_RANGES defaults to your public IP
make rdp-info
terraform -chdir=infra/terraform output -raw admin_password
make yor-tag                       # after adding a Terraform resource
```
