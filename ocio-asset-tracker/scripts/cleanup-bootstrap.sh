#!/usr/bin/env bash
# =============================================================================
# Undo scripts/bootstrap-gitlab-oidc.sh in one subscription: e.g. after it was
# run against the wrong subscription, or when the lab is retired.
#
# Removes, in this order:
#   1. every role assignment held by id-dcdti-{lab_owner}-ocio-plt-shared-iac-oidc
#      (removing the identity alone would leave "Identity not found" orphans)
#   2. rg-dcdti-{lab_owner}-ocio-plt-cicd-{location}, which holds the identity
#      and its GitLab federated credential
#
# It touches nothing else: not the Terraform-managed lab stack, not resource
# providers registered by the bootstrap (harmless to leave registered).
#
#   SUBSCRIPTION_ID=<id> LAB_OWNER=jane-doe scripts/cleanup-bootstrap.sh
#
# Shows what it found and asks before deleting anything. Set ASSUME_YES=1 to
# skip the prompt.
# =============================================================================
set -euo pipefail

: "${SUBSCRIPTION_ID:?set SUBSCRIPTION_ID (the subscription to clean up)}"
: "${LAB_OWNER:?set LAB_OWNER (e.g. jane-doe)}"
LOCATION="${LOCATION:-eastus2}"
RG="${RG:-rg-dcdti-${LAB_OWNER}-ocio-plt-cicd-${LOCATION}}"
ID="${ID:-id-dcdti-${LAB_OWNER}-ocio-plt-shared-iac-oidc}"

az account set --subscription "$SUBSCRIPTION_ID"
echo "subscription: '$(az account show --query name -o tsv)' ${SUBSCRIPTION_ID}"

if [[ "$(az group exists -n "$RG")" != "true" ]]; then
  echo "resource group ${RG} does not exist here: nothing to clean up."
  exit 0
fi

echo
echo "resources in ${RG}:"
az resource list -g "$RG" --query "[].{name:name, type:type}" -o table

PRINCIPAL_ID="$(az identity show -g "$RG" -n "$ID" --query principalId -o tsv 2>/dev/null || true)"
ASSIGNMENTS=()
if [[ -n "$PRINCIPAL_ID" ]]; then
  echo
  echo "role assignments held by ${ID} (principal ${PRINCIPAL_ID}):"
  az role assignment list --assignee "$PRINCIPAL_ID" --all \
    --query "[].{role:roleDefinitionName, scope:scope}" -o table
  mapfile -t ASSIGNMENTS < <(az role assignment list --assignee "$PRINCIPAL_ID" --all --query "[].id" -o tsv)
  [[ ${#ASSIGNMENTS[@]} -eq 0 ]] && echo "(none)"
else
  echo
  echo "identity ${ID} not found in ${RG}; only the resource group will be deleted."
fi

echo
if [[ "${ASSUME_YES:-}" != "1" ]]; then
  read -r -p "Delete ${#ASSIGNMENTS[@]} role assignment(s) and resource group ${RG}? [y/N] " ok
  [[ "$ok" == [yY]* ]] || { echo "aborted, nothing deleted."; exit 1; }
fi

if [[ ${#ASSIGNMENTS[@]} -gt 0 ]]; then
  az role assignment delete --ids "${ASSIGNMENTS[@]}" -o none
  echo "deleted ${#ASSIGNMENTS[@]} role assignment(s)"
fi

echo "deleting ${RG} (takes a minute or two)..."
az group delete -n "$RG" --yes
echo "done: ${RG} and the GitLab trust it held are gone from ${SUBSCRIPTION_ID}."
