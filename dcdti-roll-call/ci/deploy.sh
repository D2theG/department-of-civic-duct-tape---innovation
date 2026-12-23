#!/usr/bin/env bash
# Deploy stage (CodeBuild, privileged): build and push the Roll Call frontend,
# then install the AWS Load Balancer Controller, MariaDB and Unguard.
set -euo pipefail
cd "$(dirname "$0")/.."
. ./upstream.env
. ci/tf-env.sh
tf_init >/dev/null

out=$(terraform -chdir="$TF_DIR" output -json)
o() { jq -r --arg k "$1" '.[$k].value' <<<"$out"; }
region=$(o region); cluster=$(o cluster_name); vpc_id=$(o vpc_id)
ecr=$(o ecr_repository_url); db_secret=$(o mariadb_secret_arn); alb_name=$(o alb_name)
ranges=$(jq -r '.operator_source_ranges.value | join(",")' <<<"$out")
if [ -z "$ranges" ]; then
  echo "operator source ranges are empty: set /dcdti/$LAB_OWNER/roll-call/operator-source-ranges first" >&2
  exit 1
fi

work=$(mktemp -d); chmod 700 "$work"; trap 'rm -rf -- "$work"' EXIT

echo "== 1/5 Roll Call frontend image"
bash ci/fetch-upstream.sh
python3 overlays/roll-call/apply.py upstream/unguard/src/frontend-nextjs
src_rev="${CODEBUILD_RESOLVED_SOURCE_VERSION:-$(git rev-parse HEAD 2>/dev/null || echo local)}"
tag="${UNGUARD_VERSION}-rc-${src_rev:0:12}"
aws ecr get-login-password --region "$region" | docker login --username AWS --password-stdin "${ecr%%/*}"
if aws ecr describe-images --region "$region" --repository-name "${ecr#*/}" --image-ids imageTag="$tag" >/dev/null 2>&1; then
  echo "image $tag already in ECR"
else
  docker build -t "$ecr:$tag" \
    --label org.opencontainers.image.source="$UNGUARD_REPO" \
    --label org.opencontainers.image.revision="$UNGUARD_COMMIT" \
    --label dcdti.roll-call.revision="$src_rev" \
    upstream/unguard/src/frontend-nextjs
  docker push "$ecr:$tag"
fi

echo "== 2/5 kubeconfig for $cluster"
aws eks update-kubeconfig --region "$region" --name "$cluster"
kubectl get nodes -o wide

echo "== 3/5 AWS Load Balancer Controller"
jq -n --argjson tags "$(jq '.aws_tags.value' <<<"$out")" --arg cluster "$cluster" \
      --arg region "$region" --arg vpc "$vpc_id" '{
  clusterName: $cluster, region: $region, vpcId: $vpc,
  serviceAccount: { create: true, name: "aws-load-balancer-controller" },
  # Reuse the webhook TLS secret on upgrade; otherwise every upgrade issues a
  # new CA and the webhook rejects calls until the pods pick up the new cert.
  keepTLSSecret: true,
  defaultTags: ($tags + { component: "ingress" })
}' > "$work/lbc.json"
helm repo add eks https://aws.github.io/eks-charts --force-update >/dev/null
helm upgrade --install aws-load-balancer-controller eks/aws-load-balancer-controller \
  --version 3.8.0 --namespace kube-system -f "$work/lbc.json" --wait --timeout 10m
kubectl -n kube-system rollout status deployment/aws-load-balancer-controller --timeout 5m

echo "== 4/5 MariaDB"
labels=$(jq -c '.k8s_labels.value' <<<"$out")
kubectl create namespace unguard --dry-run=client -o yaml | kubectl apply -f -
kubectl label namespace unguard --overwrite $(jq -r 'to_entries[] | "\(.key)=\(.value)"' <<<"$labels")
# Install once. Chart 11.5.7 cannot upgrade a release without an app user:
# common.secrets.passwords.manage fails when the existing secret lacks
# "mariadb-password", whatever values are passed. Its values never change
# between deploys, so a deployed release is left alone (MARIADB_REINSTALL=1
# to uninstall and reinstall it; the database is not persistent).
mariadb_status=$(helm status unguard-mariadb -n unguard -o json 2>/dev/null | jq -r '.info.status // empty' || true)
if [ "$mariadb_status" = deployed ] && [ "${MARIADB_REINSTALL:-0}" != 1 ]; then
  echo "unguard-mariadb already deployed; skipping (see comment in ci/deploy.sh)"
  # Keep its taxonomy labels current without an upgrade: relabel the release's
  # objects in place. Pod-template labels are left alone (changing them would
  # restart the non-persistent database); a reinstall picks them up.
  kubectl -n unguard label --overwrite \
    statefulset,service,secret,configmap,serviceaccount,networkpolicy,poddisruptionbudget,pod \
    -l app.kubernetes.io/instance=unguard-mariadb \
    $(jq -r '(. + {component: "data-store"}) | to_entries[] | "\(.key)=\(.value)"' <<<"$labels")
else
  [ -z "$mariadb_status" ] || helm uninstall unguard-mariadb -n unguard --wait
# The password goes into a 0600 values file, never onto a command line or the log.
umask 077
aws secretsmanager get-secret-value --region "$region" --secret-id "$db_secret" \
  --query SecretString --output text \
  | jq -R --argjson labels "$labels" '{
      auth: { rootPassword: . },
      image: { repository: "bitnamilegacy/mariadb" },
      global: { security: { allowInsecureImages: true } },
      primary: { persistence: { enabled: false } },
      commonLabels: ($labels + { component: "data-store" })
    }' > "$work/mariadb.json"
umask 022
helm upgrade --install unguard-mariadb "$MARIADB_CHART" --version "$MARIADB_CHART_VERSION" \
  --namespace unguard -f "$work/mariadb.json" --wait --timeout 10m
fi

echo "== 5/5 Unguard (Roll Call)"
jq -n --argjson labels "$labels" --arg repo "$ecr" --arg tag "$tag" \
      --arg alb "$alb_name" --arg ranges "$ranges" '{
  labels: { common: ($labels + { component: "workload" }) },
  frontend: { deployment: { container: { image: { repository: $repo, tag: $tag, pullPolicy: "IfNotPresent" } } } },
  aws: { ingress: { annotations: {
    "alb.ingress.kubernetes.io/load-balancer-name": $alb,
    "alb.ingress.kubernetes.io/inbound-cidrs": $ranges
  } } }
}' > "$work/unguard.json"
helm upgrade --install unguard upstream/unguard/chart --namespace unguard \
  -f k8s/values-roll-call.yaml -f "$work/unguard.json" --wait --timeout 20m

host=""
for _ in $(seq 1 60); do
  host=$(kubectl -n unguard get ingress unguard-ingress -o jsonpath='{.status.loadBalancer.ingress[0].hostname}' 2>/dev/null || true)
  [ -n "$host" ] && break
  sleep 10
done
kubectl -n unguard get pods -o wide
echo
echo "Roll Call: http://${host:-<ALB not ready yet: kubectl -n unguard get ingress>}/ui"
echo "(reachable from: $ranges; DNS for a new ALB can take a few minutes)"
[ -n "$host" ]
