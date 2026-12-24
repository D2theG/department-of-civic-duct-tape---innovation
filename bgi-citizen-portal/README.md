# BGI Citizen Portal — Infrastructure (`division:bgi` / `sub_org:cpe`, Azure)

First deployable IaC for workload #4 in `dcdti_lab_architecture_overview.md`,
implementing the Azure and Kubernetes parts of `DCDTI-STD-001` §6.

**Status: draft v0.1.** Terraform validates against `azurerm` 5.16 and all three
Kustomize overlays render. It has **not yet been applied to a real
subscription**. See [Verify on first deploy](#verify-on-first-deploy).

This folder has the layout of the planned `dcdti-bgi-citizen-portal` monorepo
(§6.1), so it can be moved into its own repo later without changes.

```
bgi-citizen-portal/
├── Makefile                          # portable targets (laptop / GHA / GitLab / ADO)
├── infra/terraform/
│   ├── modules/dcdti-taxonomy/       # Core Five tag/label generator, reusable on AWS/GCP
│   ├── main.tf                       # RG, VNet, ACR, Azure Policy tag audits
│   ├── aks.tf                        # AKS (CNI Overlay + Cilium, OIDC, Workload ID, Entra RBAC)
│   ├── storage.tf                    # per-env DSPM storage accounts + bgi-citizen-filings
│   ├── identity.tf                   # portal-pod / CI-CD / deployer identities & roles
│   ├── telemetry.tf                  # Event Hub + Diagnostic Settings for XSIAM
│   └── outputs.tf
└── k8s/
    ├── base/                         # permissive portal Deployment/Service/SA
    ├── components/hardened-pod/      # non-root, RO rootfs, drop ALL, seccomp
    └── overlays/{dev,stage,prod}/    # posture gradient (§6.3)
```

## What gets deployed

| Tier | Resource | Name | Notes |
| --- | --- | --- | --- |
| shared | Resource group | `rg-dcdti-{lab_owner}-bgi-cpe-{region}` | tagged `prod/high` + `lab_owner_email`, `lab_ttl_date` |
| shared | VNet / subnet | `vnet-dcdti-{lab_owner}-bgi-cpe` `10.42.0.0/16` / `snet-aks-workloads` | |
| shared | ACR (Standard) | `acrdcdtibgi{suffix}` | `admin_enabled` = `enable_cspm_misconfigs` |
| shared | AKS | `aks-dcdti-{lab_owner}-bgi`, pool `systempool` | node RG `…-aksnodes`; VMSS tags and node labels carry the taxonomy |
| shared | Azure Policy ×6 | `audit-tag-{org,division,sub_org,env,criticality,lab_owner}` | built-in *Require a tag on resources*, `enforce = false` |
| shared | Event Hub | `evhns-dcdti-{lab_owner}-xsiam-{suffix}` / `evh-xsiam-cloud-logs` / `cg-cortex-xsiam` | Standard tier, 4 partitions |
| shared | Diagnostic settings | AKS `kube-audit-admin`, `guard`; Blob `StorageRead/Write/Delete` ×3 | → Event Hub |
| shared | Identity | `id-dcdti-{lab_owner}-bgi-cpe-shared-cicd-oidc` | CI/CD identity uses OIDC only, no secrets |
| dev/stage/prod | Storage | `stbgicpe{env}{suffix}` / `bgi-citizen-filings` | `data_class=citizen-pii-synthetic` |
| dev/stage/prod | Pod identity | `id-dcdti-{lab_owner}-bgi-cpe-{env}-portal-pod` | federated to `sa-bgi-citizen-portal-app` in each namespace |
| dev/stage/prod | Namespace + workload | `bgi-citizen-portal-{env}` | see posture table |

### Posture gradient as built

| Control | dev | stage | prod |
| --- | --- | --- | --- |
| Pod securityContext | none | hardened | hardened |
| Replicas | 1 | 1 | 2 |
| Exposure | public LB (source-restricted by default) | ClusterIP | ClusterIP |
| NetworkPolicy | none | default-deny ingress | default-deny all, egress DNS + 443 only |
| Pod identity → storage | Blob **Data Contributor** on account | Blob Data Reader on account | Blob Data Reader on container only |
| Static credential | account key Secret mounted (if misconfigs on) | none | none |
| Storage shared keys | on (if misconfigs on) | off | off |
| `allow_nested_items_to_be_public` | `true` (if misconfigs on) | `false` | `false` |

## Prerequisites

- Azure subscription with Owner (or Contributor + User Access Administrator) rights,
  since the stack creates role assignments.
- `az` CLI (logged in), `terraform` ≥ 1.9, `kubectl`, `kubelogin`, `jq`, GNU `make`.
- Providers registered: `Microsoft.ContainerService`, `Microsoft.ContainerRegistry`,
  `Microsoft.EventHub`, `Microsoft.Storage`, `Microsoft.ManagedIdentity`,
  `Microsoft.Network`, `Microsoft.PolicyInsights`.

## Deploy

```bash
cd bgi-citizen-portal
az login && az account set --subscription <sub-id>
make help                      # shows the derived LAB_OWNER / LAB_TTL_DATE
make up LAB_OWNER=jane-doe     # tf init/plan/apply → kubeconfig → dev, stage, prod
make dev-url
```

To deploy the **BGI-branded image** instead of stock Juice Shop:

```bash
make image-build UPSTREAM_SOURCE=image   # fast: reuses the published upstream image
make image-push                          # prints the IMAGE=... to deploy
make k8s-deploy-all IMAGE=<printed value>
```

`UPSTREAM_SOURCE=source` (the default) builds Juice Shop from the
`upstream/juice-shop` submodule. It took about 3 minutes on 4 cores in testing,
and the SBOM matches the build exactly. `make sbom` exports it to `dist/sbom/`.
Behind a TLS-intercepting proxy, pass `EXTRA_CA=/path/to/ca-bundle.crt`.

### DSPM fixtures

```bash
make dspm-deps          # azure-identity, azure-storage-blob
make dspm-preview       # writes build/dspm/<env>/ locally, no Azure
make dspm-seed          # uploads to stbgicpe{dev,stage,prod}* with Blob index tags
```

The data is fictitious and deterministic: `BGI-CID-*` citizen IDs, tax IDs in the
never-issued `666-` area, Luhn-valid `400000…` test tokens, `@citizen.example`
addresses and `555-01xx` phone numbers. Rows are 15/75/250 per env. Each env also
gets a zero-PII control file, and dev gets the CUI-marked memo, tagged
`data_class=internal`. Setting Blob index tags needs the custom *Blob Index Tag
Writer* role, which Terraform grants to the deployer and the CI identity.

Or step by step: `make tf-init tf-plan tf-apply`, `make aks-creds`,
`make k8s-deploy ENV=dev` (then `stage`, `prod`).

After adding a Terraform resource, run `make yor-tag` so it gets a `yor_trace`
code-to-cloud tag. CI fails until it has one (see
[docs/gitlab-cicd.md](docs/gitlab-cicd.md#yor-code-to-cloud-tags)).

Useful knobs (Make variables / `terraform.tfvars`):

| Knob | Default | Effect |
| --- | --- | --- |
| `LAB_OWNER` | derived from `az account show` or `git config user.email` | the `lab_owner` slug |
| `LAB_TTL_DAYS` | `7` | sets `lab_ttl_date` (today + N days) |
| `LAB_TTL_DATE` | today + `LAB_TTL_DAYS` | fixed `lab_ttl_date`, e.g. the lab subscription's expiry (CI variable in GitLab) |
| `DEV_LB_SOURCE_RANGES` | your public IP `/32` (comma-separate several CIDRs) | `0.0.0.0/0` exposes dev to the whole internet |
| `IMAGE` | upstream `bkimminich/juice-shop:v20.5.0` | e.g. the ACR `sha-…` image once `Dockerfile.bgi` exists |
| `enable_cspm_misconfigs` | `true` | `false` gives a clean baseline |
| `enable_xsiam_eventhub` | `true` | turn off the Event Hub and diagnostic settings |

Tear down: `make down`.

**Rough cost** at defaults (2 × D4as_v5, Event Hub Standard 1 TU, ACR Standard,
one public LB): about US$10/day. Most of that is the nodes. Destroy the stack
when you are not using it.

## XSIAM hookup (manual for now)

The Event Hub carries Azure-level logs (AKS audit, Blob data-plane), which
XSIAM's Azure content parses as is. With the state in GitLab, read the
listen-only connection string with the Azure CLI:

```bash
RG=rg-dcdti-<lab_owner>-bgi-cpe-eastus2
NS=$(az eventhubs namespace list -g "$RG" --query "[0].name" -o tsv)
az eventhubs namespace authorization-rule keys list -g "$RG" --namespace-name "$NS" \
  --name rule-cortex-xsiam-listen --query primaryConnectionString -o tsv
# Event Hub: evh-xsiam-cloud-logs   consumer group: cg-cortex-xsiam
```

The collector also needs a checkpoint storage account: `stdcdtixsiam<suffix>`.
Read its connection string with
`az storage account show-connection-string -g "$RG" -n stdcdtixsiam<suffix> --query connectionString -o tsv`.
It denies network access by default (tenant policy), so put XSIAM's egress
IPs for your tenant's region in the `XSIAM_EGRESS_IPS` CI/CD variable
(comma-separated) and re-run the pipeline: they are allowed on that account
only (`xsiam_collector_ip_ranges`), not on the citizen filings storage.

With local state, Terraform prints the same values:

```bash
terraform -chdir=infra/terraform output eventhub
terraform -chdir=infra/terraform output -raw xsiam_eventhub_connection_string   # listen-only; paste into the XSIAM Event Hub collector
terraform -chdir=infra/terraform output -json taxonomy_lookup                  # rows for bgi_taxonomy_lookup
```

## Not in this cut (next phases)

1. ~~Submodule, overlay, `Dockerfile.bgi`, SBOM~~ (done). ~~Brand kit~~ (done: `design/brand/`, `bgi-theme.css`).
2. ~~DSPM fixture seeder~~ (done: `dspm/seed_fixtures.py`, `make dspm-preview` / `make dspm-seed`; part of `make up`).
3. `xsiam-logging` namespace + Fluent Bit DaemonSet → XSIAM HTTP collector.
4. Cortex XDR/XSIAM Kubernetes agent DaemonSet.
5. ~~CI pipeline~~ (done for GitLab: `.gitlab-ci.yml`, `docs/gitlab-cicd.md`). Remaining: Cortex Cloud AppSec scan jobs with warn/block gates.
6. Entra groups and personas (§1.2, §4.2) and their role assignments. These belong to ocio/plt.
7. Cilium FQDN egress policy for prod; ingress controller for prod.
8. ~~Juice Shop overlay, BGI assets, theme, CUI memo in `/ftp` and dev storage~~ (done).

## Verify on first deploy

These depend on runtime behaviour that schema validation cannot check:

- **Juice Shop with a read-only root filesystem (stage/prod).** The init container
  copies `ftp/`, `frontend/dist/`, `data/` and `i18n/` into emptyDirs, using the
  image's own `/nodejs/bin/node` because the image has no shell. If the app writes
  anywhere else at startup, add another emptyDir to
  `k8s/components/hardened-pod/deployment-patch.yaml`.
- **`node_provisioning_profile { mode = "Manual" }`.** azurerm 5.x requires this block.
  `Manual` is the AKS API value for classic node pools.
- **Prod port-forward.** With default-deny ingress, `kubectl port-forward` to prod may be
  blocked by Cilium. Use stage or dev for manual checks.
