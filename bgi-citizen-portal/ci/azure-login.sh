#!/usr/bin/env bash
# Sign in to Azure with the job's GitLab OIDC token (no stored secrets).
#   source ci/azure-login.sh <client-id>
# Exports ARM_* for Terraform and AZURE_* for azure-identity (DefaultAzureCredential).
set -euo pipefail
client_id="${1:?usage: ci/azure-login.sh <client-id>}"
: "${AZURE_ID_TOKEN:?id_tokens: AZURE_ID_TOKEN missing from the job}"
: "${ARM_TENANT_ID:?set ARM_TENANT_ID in CI/CD variables}"
: "${ARM_SUBSCRIPTION_ID:?set ARM_SUBSCRIPTION_ID in CI/CD variables}"

token_file="${CI_BUILDS_DIR:-/tmp}/.azure-federated-token"
printf '%s' "$AZURE_ID_TOKEN" > "$token_file"
chmod 600 "$token_file"

export ARM_CLIENT_ID="$client_id" ARM_USE_OIDC=true ARM_OIDC_TOKEN="$AZURE_ID_TOKEN"
export AZURE_CLIENT_ID="$client_id" AZURE_TENANT_ID="$ARM_TENANT_ID" AZURE_FEDERATED_TOKEN_FILE="$token_file"

if command -v az >/dev/null; then
  az login --service-principal -u "$client_id" -t "$ARM_TENANT_ID" \
    --federated-token "$AZURE_ID_TOKEN" --allow-no-subscriptions -o none
  az account set -s "$ARM_SUBSCRIPTION_ID"
fi
