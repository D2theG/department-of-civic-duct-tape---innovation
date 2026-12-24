#!/usr/bin/env bash
# =============================================================================
# One-time bootstrap: keyless GitLab CI -> Azure trust for the OCIO asset tracker.
#
# Creates, outside the Terraform-managed stack:
#   rg-dcdti-{lab_owner}-ocio-plt-cicd-{location}
#   id-dcdti-{lab_owner}-ocio-plt-shared-iac-oidc  (user-assigned managed identity)
#     federated credential: https://gitlab.com, project_path:<project>:ref_type:branch:ref:<branch>
#     Contributor + User Access Administrator on the subscription
#
# Same pattern as the BGI portal's bootstrap; a separate identity keeps the two
# projects' pipelines apart (DCDTI-STD-001 §4.2).
#
# Run once with Owner on the lab subscription:
#   LAB_OWNER=jane-doe GITLAB_PROJECT=group/project scripts/bootstrap-gitlab-oidc.sh
# Idempotent: re-running updates nothing that already exists.
# =============================================================================
set -euo pipefail

: "${LAB_OWNER:?set LAB_OWNER (e.g. jane-doe)}"
GITLAB_PROJECT="${GITLAB_PROJECT:-dcdti-ocio-cloud-platform-foundation/ocio-asset-tracker}"
GITLAB_BRANCH="${GITLAB_BRANCH:-main}"
LOCATION="${LOCATION:-eastus2}"
SUBSCRIPTION_ID="${SUBSCRIPTION_ID:-$(az account show --query id -o tsv)}"
# Everything below (providers, RG, identity, roles) goes to this subscription.
az account set --subscription "$SUBSCRIPTION_ID"
TENANT_ID="$(az account show --query tenantId -o tsv)"
SUBSCRIPTION_NAME="$(az account show --query name -o tsv)"

[[ "$LAB_OWNER" =~ ^[a-z][a-z0-9-]{0,18}[a-z0-9]$ ]] || { echo "LAB_OWNER must match ^[a-z][a-z0-9-]{0,18}[a-z0-9]\$"; exit 1; }

RG="rg-dcdti-${LAB_OWNER}-ocio-plt-cicd-${LOCATION}"
ID="id-dcdti-${LAB_OWNER}-ocio-plt-shared-iac-oidc"
SCOPE="/subscriptions/${SUBSCRIPTION_ID}"
SUBJECT="project_path:${GITLAB_PROJECT}:ref_type:branch:ref:${GITLAB_BRANCH}"
TAGS=(org=dcdti division=ocio sub_org=plt owned_by=plt env=prod criticality=high "lab_owner=${LAB_OWNER}"
      app=ocio-asset-tracker component=identity sec_plane=cortex-native managed_by=bootstrap-script)

echo "subscription '${SUBSCRIPTION_NAME}' ${SUBSCRIPTION_ID} (tenant ${TENANT_ID})"
if [[ -t 0 ]]; then read -r -p "Bootstrap this subscription? [y/N] " ok; [[ "$ok" == [yY]* ]] || exit 1; fi
echo "trusting GitLab subject: ${SUBJECT}"

# A new subscription has most resource providers unregistered.
# (SqlVirtualMachine is the SQL IaaS Agent, used by azurerm_mssql_virtual_machine.)
for ns in Microsoft.Compute Microsoft.Network Microsoft.ManagedIdentity Microsoft.SqlVirtualMachine \
          Microsoft.Insights Microsoft.PolicyInsights; do
  az provider register --namespace "$ns" -o none
done

az group create -n "$RG" -l "$LOCATION" --tags "${TAGS[@]}" -o none
az identity create -g "$RG" -n "$ID" -l "$LOCATION" --tags "${TAGS[@]}" -o none
CLIENT_ID="$(az identity show -g "$RG" -n "$ID" --query clientId -o tsv)"
PRINCIPAL_ID="$(az identity show -g "$RG" -n "$ID" --query principalId -o tsv)"

if ! az identity federated-credential show -g "$RG" --identity-name "$ID" -n "gitlab-${GITLAB_BRANCH}" -o none 2>/dev/null; then
  az identity federated-credential create -g "$RG" --identity-name "$ID" -n "gitlab-${GITLAB_BRANCH}" \
    --issuer https://gitlab.com --subject "$SUBJECT" --audiences api://AzureADTokenExchange -o none
fi

# Contributor builds the stack; User Access Administrator lets Terraform create
# the web VM identity's role assignment (DCDTI-STD-001 §4.2).
for role in "Contributor" "User Access Administrator"; do
  if [[ -z "$(az role assignment list --assignee "$PRINCIPAL_ID" --role "$role" --scope "$SCOPE" --query '[0].id' -o tsv)" ]]; then
    for i in $(seq 1 20); do
      az role assignment create --assignee-object-id "$PRINCIPAL_ID" --assignee-principal-type ServicePrincipal \
        --role "$role" --scope "$SCOPE" -o none && break
      if [[ $i == 20 ]]; then
        echo "Could not assign '$role' to $ID after 20 attempts. Re-run this script in a few minutes." >&2
        exit 1
      fi
      echo "waiting for the new identity to replicate ($i/20)..."; sleep 30
    done
    echo "assigned: $role"
  fi
done

cat <<EOF

Done. Add these in GitLab: ${GITLAB_PROJECT} > Settings > CI/CD > Variables
(none are secrets; mark them Protected so only ${GITLAB_BRANCH} sees them):

  ARM_CLIENT_ID          ${CLIENT_ID}
  ARM_TENANT_ID          ${TENANT_ID}
  ARM_SUBSCRIPTION_ID    ${SUBSCRIPTION_ID}
  LAB_OWNER              ${LAB_OWNER}
  LAB_OWNER_EMAIL        <your lab email>
  OPERATOR_SOURCE_RANGES <your public IP>/32   (who may reach the web VM: HTTP, and RDP in the legacy posture)

Or paste this block into the Claude session and it sets them for you.

Then protect ${GITLAB_BRANCH} (Settings > Repository > Protected branches):
anyone who can push there can act as this identity.
EOF
