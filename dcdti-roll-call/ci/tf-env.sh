#!/usr/bin/env bash
# Sourced by the buildspecs: Terraform inputs and S3 backend init.
# CodeBuild provides AWS_REGION, LAB_OWNER, TF_STATE_BUCKET and the
# Parameter Store values (OPERATOR_SOURCE_RANGES, ...).
# (sourced into the CodeBuild shell: no set -e here)

csv_to_json() { # "a, b" -> ["a","b"];  "" or "none" -> []
  local v="${1:-}"
  if [ -z "${v// /}" ] || [ "$v" = "none" ]; then echo '[]'; return; fi
  printf '%s' "$v" | tr ',' '\n' | sed 's/^ *//; s/ *$//' | grep -v '^$' | jq -R . | jq -sc .
}

export TF_IN_AUTOMATION=1 TF_INPUT=0
export TF_VAR_region="${AWS_REGION:?}"
export TF_VAR_lab_owner="${LAB_OWNER:?}"
export TF_VAR_lab_owner_email="${LAB_OWNER_EMAIL:-}"
export TF_VAR_lab_ttl_date="${LAB_TTL_DATE:-}"
TF_VAR_operator_source_ranges=$(csv_to_json "${OPERATOR_SOURCE_RANGES:-}")
TF_VAR_eks_admin_principals=$(csv_to_json "${EKS_ADMIN_PRINCIPALS:-}")
export TF_VAR_operator_source_ranges TF_VAR_eks_admin_principals
[ -n "$TF_VAR_lab_owner_email" ] || unset TF_VAR_lab_owner_email
[ -n "$TF_VAR_lab_ttl_date" ] || unset TF_VAR_lab_ttl_date

TF_DIR="${CODEBUILD_SRC_DIR:-$(pwd)}/infra/terraform"
export TF_DIR

tf_init() {
  terraform -chdir="$TF_DIR" init -input=false \
    -backend-config="bucket=${TF_STATE_BUCKET:?}" \
    -backend-config="key=dcdti-roll-call/${LAB_OWNER}/terraform.tfstate" \
    -backend-config="region=${AWS_REGION}" \
    -backend-config="use_lockfile=true" \
    -backend-config="encrypt=true"
}
