#!/usr/bin/env bash
# Manual teardown: delete the Helm releases (the ingress owns the ALB and its
# security groups, which would otherwise block VPC deletion), then destroy.
set -euo pipefail
cd "$(dirname "$0")/.."
. ci/tf-env.sh
tf_init >/dev/null

out=$(terraform -chdir="$TF_DIR" output -json 2>/dev/null || echo '{}')
cluster=$(jq -r '.cluster_name.value // empty' <<<"$out")
region=$(jq -r '.region.value // empty' <<<"$out")

if [ -n "$cluster" ] && aws eks describe-cluster --region "$region" --name "$cluster" >/dev/null 2>&1; then
  aws eks update-kubeconfig --region "$region" --name "$cluster"
  helm uninstall unguard -n unguard --wait --timeout 10m || true
  # Give the controller time to delete the ALB before it is removed itself.
  for _ in $(seq 1 30); do
    kubectl -n unguard get ingress unguard-ingress >/dev/null 2>&1 || break
    sleep 10
  done
  helm uninstall unguard-mariadb -n unguard --wait || true
  helm uninstall aws-load-balancer-controller -n kube-system --wait || true
fi

terraform -chdir="$TF_DIR" destroy -auto-approve -input=false
