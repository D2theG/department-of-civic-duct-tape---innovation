#!/usr/bin/env bash
# Tools for GitLab CI jobs on mcr.microsoft.com/azure-cli (Azure Linux 3).
#   ci/install-tools.sh            make, jq, git, terraform
#   ci/install-tools.sh kube       + kubectl, kubelogin
#   ci/install-tools.sh docker     + docker CLI, buildx (talks to the dind service)
set -euo pipefail
TF_VERSION="${TF_VERSION:-1.17.3}"

pkgs=(make jq unzip git)
for extra in "$@"; do
  case "$extra" in
    docker) pkgs+=(moby-cli moby-buildx) ;;
    kube) ;;
    *) echo "unknown tool set: $extra" >&2; exit 2 ;;
  esac
done
tdnf -y -q install "${pkgs[@]}" >/dev/null

if ! command -v terraform >/dev/null; then
  curl -fsSLo /tmp/terraform.zip "https://releases.hashicorp.com/terraform/${TF_VERSION}/terraform_${TF_VERSION}_linux_amd64.zip"
  unzip -qo /tmp/terraform.zip terraform -d /usr/local/bin
fi

if [[ " $* " == *" kube "* ]] && ! command -v kubelogin >/dev/null; then
  az aks install-cli --only-show-errors >/dev/null
fi

terraform version | head -1
