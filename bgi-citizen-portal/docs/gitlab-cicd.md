# GitLab CI/CD (gitlab.com Free)

Project: `dcdti-bgi-citizen-portal-engineering/bgi-citizen-portal` (private).
Pipeline: [`.gitlab-ci.yml`](../.gitlab-ci.yml). Every job calls the same `make`
targets you run locally, so the pipeline and a laptop deploy stay identical.

## Flow

| Trigger | Jobs |
|---|---|
| Merge request | `validate`: `terraform fmt`/`validate`, `make yor-check` (every taggable resource has a `yor_trace`), Kustomize render of all three overlays, shell syntax. No cloud access. |
| Push to `main` | `validate` → `plan` → **`apply` (manual)** → `dspm-seed` → `deploy`; `build-image` runs in parallel from the start |
| Manual on `main` | `destroy`: namespaces, then `terraform destroy` |

Every Azure job is skipped until the CI/CD variables below exist, so pushes made
before the bootstrap cost only the `validate` job.

## Identities (keyless)

Each Azure job requests a GitLab OIDC token (`id_tokens`, audience
`api://AzureADTokenExchange`) and exchanges it for an Entra token. No client
secret is stored anywhere. Both identities trust only
`project_path:dcdti-bgi-citizen-portal-engineering/bgi-citizen-portal:ref_type:branch:ref:main`.

| Identity | Created by | Roles | Jobs |
|---|---|---|---|
| `id-dcdti-{lab_owner}-bgi-cpe-shared-iac-oidc` | `scripts/bootstrap-gitlab-oidc.sh` (once) | Contributor + User Access Administrator on the subscription; through `grant_deployer_roles`, also AKS RBAC Cluster Admin | `plan`, `apply`, `dspm-seed`, `deploy`, `destroy` |
| `id-dcdti-{lab_owner}-bgi-cpe-shared-cicd-oidc` | Terraform (`identity.tf`), trust from `TF_VAR_cicd_federated_credentials` | Blob Data Contributor + blob tag writer on the three DSPM accounts; AcrPush when `enable_acr = true` | (reserved; unused while `enable_acr = false`) |

The IaC identity is broad by design: it creates role assignments and the custom
tag-writer role. That's acceptable in a dedicated lab subscription, and it's a
good CIEM finding to show.

## State

GitLab-managed Terraform state (available on Free), one state per operator:
`bgi-cpe-${LAB_OWNER}`. CI writes `infra/terraform/backend_override.tf`
(`backend "http" {}`) at runtime, so local runs keep their own backend choice.
To use the same state from a laptop, see GitLab: *Operate > Terraform states >
Copy Terraform init command*.

## One-time setup

1. With Owner on the lab subscription:

   ```bash
   LAB_OWNER=jane-doe scripts/bootstrap-gitlab-oidc.sh
   ```

2. In GitLab: *Settings > CI/CD > Variables*. Add the values the script printed. All are identifiers, not secrets. Mark them **Protected**:

   | Variable | Value |
   |---|---|
   | `ARM_CLIENT_ID` | IaC identity client ID |
   | `ARM_TENANT_ID` | tenant ID |
   | `ARM_SUBSCRIPTION_ID` | lab subscription ID |
   | `LAB_OWNER` | e.g. `jane-doe` |
   | `LAB_OWNER_EMAIL` | lab contact email (tag) |
   | `DEV_LB_SOURCE_RANGES` | e.g. `203.0.113.7/32`, or comma-separated CIDRs (`203.0.113.7/32,198.51.100.4/32`). Who may reach the dev LoadBalancer; also allowed through the storage firewalls. `deploy` is skipped without it. |
   | `LAB_TTL_DATE` | optional, `YYYY-MM-DD`: the `lab_ttl_date` tag. Set it to the date the lab subscription expires. Without it the date is "today + 7 days", which changes every tag on every new day's plan. |
   | `XSIAM_EGRESS_IPS` | optional, comma-separated IPs/CIDRs: the XSIAM collector's egress addresses. Opens the XSIAM checkpoint storage account's firewall (only that account) so the Event Hub collector can save checkpoints. |
   | `TF_VAR_aks_admin_group_object_ids` | optional, e.g. `["<entra-group-object-id>"]` |

   Ran the bootstrap in the wrong subscription? `SUBSCRIPTION_ID=<that-id>
   LAB_OWNER=jane-doe scripts/cleanup-bootstrap.sh` removes its role
   assignments and resource group again (it asks first).

3. Keep `main` protected (the default). Anyone who can push to `main` can act
   as both identities.
4. Run a pipeline on `main` (*Build > Pipelines > Run pipeline*), review the
   `plan` log, then press play on `apply`.

## Container registry

`build-image` pushes `$CI_REGISTRY_IMAGE/bgi-citizen-portal:sha-<commit>` with
the job token. `deploy` creates the `bgi-registry-pull` image pull secret in each
namespace from two CI/CD variables, both Protected (the token also Masked):
`REGISTRY_PULL_USER` and `REGISTRY_PULL_TOKEN`, a project deploy token with
`read_registry` scope only (*Settings > Repository > Deploy tokens*, expires
2027-12-31). `deploy` is skipped until both are set.

To go back to ACR in a tenant that allows it: remove `TF_VAR_enable_acr` and
`IMAGE_REPO` from `.gitlab-ci.yml`. The kubelet's AcrPull role then handles pulls.

## Tenant guardrails

Corporate tenants often enforce deny policies and limits that a clean lab
subscription doesn't have. The stack copes with the common ones:

| Guardrail | How the stack handles it |
|---|---|
| "Storage accounts should restrict network access" (deny) | Every storage account defaults to **deny**. Allowed: `storage_allowed_ip_ranges` (the Makefile sets it from `DEV_LB_SOURCE_RANGES`), on the XSIAM checkpoint account also `xsiam_collector_ip_ranges` (CI: `XSIAM_EGRESS_IPS`), the AKS subnet (service endpoint), and trusted Azure services. Terraform manages storage through ARM only (`features.storage.data_plane_available = false`). |
| Custom role definition limit reached | `use_custom_blob_tag_role = false` (the default) assigns built-in Storage Blob Data Owner in place of the narrow custom tag-writer role. |
| Policy forces container registries private (Modify effect); Standard ACR can't be private | CI sets `TF_VAR_enable_acr=false`. Images go to this project's **GitLab Container Registry** (job token push); AKS pulls with a `read_registry` deploy token stored as the `bgi-registry-pull` secret on the portal service account. |
| VM sizes restricted per subscription | Default node size is `Standard_D4s_v5`. Override with `TF_VAR_aks_node_vm_size`. |

`dspm-seed` runs from a GitLab runner, outside the storage firewalls. It adds
the runner's egress IP to the three DSPM accounts, uploads, and removes the IP
in `after_script`, which also runs when the job fails.

For XSIAM to read checkpoints, add the collector's egress IPs to
`storage_allowed_ip_ranges`. The Event Hub itself stays public.

## Yor code-to-cloud tags

Every taggable Terraform resource carries a `yor_trace` tag: a UUID that
[Yor](https://github.com/bridgecrewio/yor) wrote into the code once. Terraform
applies it to the deployed resource, and Cortex Cloud matches the cloud tag to
the block in this repo. The UUID lives in the code, so it stays the same across
plans, applies and rebuilds.

- **Adding a resource:** run `make yor-tag` and commit the result. Otherwise the
  `validate` job fails at `make yor-check`. The pipeline never writes to the
  repo itself.
- **Only `yor_trace`.** Yor's `git` tag group (`git_last_modified_by` and so on)
  would put committer e-mail addresses into cloud tags, so it is left out.
- **`for_each` resources share one trace.** The three DSPM storage accounts and
  the three portal-pod identities come from one block each, so all three carry
  the same `yor_trace`. That is what code-to-cloud expects: one block, many
  resources.
- **Not taggable in Azure,** so they carry no trace: role assignments and
  definitions, federated credentials, subnets, Blob containers, Event Hubs,
  consumer groups and auth rules, diagnostic settings and policy assignments.
- **Kubernetes workloads.** Yor does not tag Kubernetes manifests (it handles
  Terraform, CloudFormation and Serverless). The pods are mapped to code through
  the image built from this repo in the GitLab registry.
- **Version.** CI installs Yor `0.1.200` from its GitHub release and checks the
  SHA-256 (`ci/install-tools.sh yor`). That release tries to download whole
  provider plugins to read their schemas; the Make targets point that one
  command at a dead local proxy so it falls back to its built-in type list (the
  same result for azurerm, without about 1 GB of downloads on each run).

## Notes

- **Compute minutes.** Free includes 400 per month on shared runners. A full
  `main` run on the fast image path (`UPSTREAM_SOURCE=image`) is roughly 15–25
  minutes, mostly AKS creation on first apply and rollouts. Setting
  `UPSTREAM_SOURCE=source` rebuilds Juice Shop and adds about 5 minutes. A project
  runner on your own machine is unlimited.
- **API server allowlist.** Shared runners have no fixed IPs. If you set
  `api_server_authorized_ip_ranges`, `deploy` can't reach the cluster unless
  you use your own runner.
- **The XSIAM Event Hub connection string** never leaves Terraform state, which
  is encrypted at rest by GitLab. Read it locally with
  `terraform output -raw xsiam_eventhub_connection_string` and paste it into
  the XSIAM collector.
- **Upstream source.** The GitLab project has no submodule. `make submodule`
  shallow-clones `juice-shop` at `v20.5.0` when a source build needs it.
- **Next:** Cortex Cloud AppSec scan jobs (SAST, SCA, IaC, secrets, image) on
  merge requests, with warn/block modes (DCDTI-STD-001 §4.4).
