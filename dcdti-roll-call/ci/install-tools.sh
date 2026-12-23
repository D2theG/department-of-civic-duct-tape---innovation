#!/usr/bin/env bash
# Install pinned CLIs into /usr/local/bin on the CodeBuild image (Amazon Linux
# 2023, x86_64). Each download is checked against the checksum the same
# vendor publishes next to it.  Usage: ci/install-tools.sh terraform helm kubectl
set -euo pipefail

TERRAFORM_VERSION=1.17.3
HELM_VERSION=3.22.2
KUBECTL_VERSION=1.36.8

tmp=$(mktemp -d); trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"

for tool in "$@"; do
  case "$tool" in
    terraform)
      f="terraform_${TERRAFORM_VERSION}_linux_amd64.zip"
      base="https://releases.hashicorp.com/terraform/${TERRAFORM_VERSION}"
      curl -fsSLO "$base/$f"
      curl -fsSL "$base/terraform_${TERRAFORM_VERSION}_SHA256SUMS" | grep " $f\$" | sha256sum -c -
      unzip -oq "$f" terraform && install -m 0755 terraform /usr/local/bin/terraform ;;
    helm)
      f="helm-v${HELM_VERSION}-linux-amd64.tar.gz"
      curl -fsSLO "https://get.helm.sh/$f"
      echo "$(curl -fsSL "https://get.helm.sh/$f.sha256sum" | awk '{print $1}')  $f" | sha256sum -c -
      tar -xzf "$f" linux-amd64/helm && install -m 0755 linux-amd64/helm /usr/local/bin/helm ;;
    kubectl)
      base="https://dl.k8s.io/release/v${KUBECTL_VERSION}/bin/linux/amd64"
      curl -fsSLO "$base/kubectl"
      echo "$(curl -fsSL "$base/kubectl.sha256")  kubectl" | sha256sum -c -
      install -m 0755 kubectl /usr/local/bin/kubectl ;;
    *) echo "unknown tool: $tool" >&2; exit 2 ;;
  esac
done
