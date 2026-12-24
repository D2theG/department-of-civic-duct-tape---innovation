# =============================================================================
# BGI Citizen Portal (division:bgi / sub_org:cpe) - portable automation targets
#
# Orchestrator-agnostic: the same targets run on a laptop, GitHub Actions,
# GitLab CI or Azure DevOps (DCDTI-STD-001 §4.4).
#
#   make help
# =============================================================================

SHELL := /usr/bin/env bash
.SHELLFLAGS := -eu -o pipefail -c
.DEFAULT_GOAL := help

TF_DIR    := infra/terraform
K8S_DIR   := k8s
BUILD_DIR := build
ENVS      := dev stage prod
ENV       ?= dev

# --- lab_owner: explicit, else derived from az CLI / git identity -----------
# Normalized to ^[a-z][a-z0-9-]{0,18}[a-z0-9]$ (DCDTI-STD-001 §2.1).
define normalize_owner
$(shell printf '%s' "$(1)" | cut -d@ -f1 | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9\n' '-' | sed -E 's/^[^a-z]+//; s/-+/-/g' | cut -c1-20 | sed -E 's/-+$$//')
endef

LAB_OWNER_SOURCE ?= $(or $(shell az account show --query user.name -o tsv 2>/dev/null),$(shell git config user.email 2>/dev/null))
LAB_OWNER        ?= $(call normalize_owner,$(LAB_OWNER_SOURCE))
LAB_OWNER_EMAIL  ?= $(shell git config user.email 2>/dev/null)
LAB_TTL_DAYS     ?= 7
LAB_TTL_DATE     ?= $(shell date -u -d "+$(LAB_TTL_DAYS) days" +%F 2>/dev/null || date -u -v+$(LAB_TTL_DAYS)d +%F)

# Source ranges allowed to reach the dev LoadBalancer. Default: your public IP.
# Evaluated once (:=) and only when unset: the exported TF_VAR_storage_allowed_ip_ranges
# below expands it, and a recursive $(shell) default there crashed make on MR
# pipelines, where the protected CI variable is absent.
ifeq ($(origin DEV_LB_SOURCE_RANGES),undefined)
DEV_LB_SOURCE_RANGES := $(shell curl -fsS https://api.ipify.org 2>/dev/null | sed 's|$$|/32|')
endif

# "a/32, b/32" (comma or space separated) -> ["a/32","b/32"] for TF_VAR_ lists
comma := ,
empty :=
space := $(empty) $(empty)
tf_list = [$(subst $(space),$(comma),$(patsubst %,"%",$(strip $(subst $(comma),$(space),$(1)))))]

# Image override, e.g. IMAGE=acrdcdtibgiabc123.azurecr.io/bgi/cpe/bgi-citizen-portal:sha-1a2b3c4
IMAGE ?=

export TF_VAR_lab_owner       = $(LAB_OWNER)
export TF_VAR_lab_owner_email = $(LAB_OWNER_EMAIL)
export TF_VAR_lab_ttl_date    = $(LAB_TTL_DATE)
# Storage firewalls allow the same operator ranges as the dev LoadBalancer.
export TF_VAR_storage_allowed_ip_ranges = $(call tf_list,$(DEV_LB_SOURCE_RANGES))

tf_out = terraform -chdir=$(TF_DIR) output -raw $(1)
tf_json = terraform -chdir=$(TF_DIR) output -json $(1)

.PHONY: help
help: ## Show targets
	@awk 'BEGIN{FS=":.*##"} /^[a-zA-Z0-9_-]+:.*##/{printf "  \033[36m%-20s\033[0m %s\n",$$1,$$2}' $(MAKEFILE_LIST)
	@echo
	@echo "  LAB_OWNER=$(LAB_OWNER)  LAB_TTL_DATE=$(LAB_TTL_DATE)  ENV=$(ENV)"

.PHONY: check-owner
check-owner:
	@[[ "$(LAB_OWNER)" =~ ^[a-z][a-z0-9-]{0,18}[a-z0-9]$$ ]] || { echo "LAB_OWNER '$(LAB_OWNER)' invalid; pass LAB_OWNER=jane-doe"; exit 1; }

# --- Terraform ---------------------------------------------------------------

.PHONY: tf-init tf-plan tf-apply tf-destroy tf-output
tf-init: ## terraform init (uses backend.hcl if present)
	@if [[ -f $(TF_DIR)/backend.hcl ]]; then terraform -chdir=$(TF_DIR) init -backend-config=backend.hcl; else terraform -chdir=$(TF_DIR) init; fi

tf-plan: check-owner ## terraform plan
	terraform -chdir=$(TF_DIR) plan -out=tfplan

tf-apply: check-owner ## terraform apply the saved plan (run tf-plan first)
	terraform -chdir=$(TF_DIR) apply tfplan

tf-destroy: check-owner ## Destroy the whole lab stack
	terraform -chdir=$(TF_DIR) destroy

tf-output: ## Show Terraform outputs
	terraform -chdir=$(TF_DIR) output

# --- Yor code-to-cloud tags ---------------------------------------------------------
# Yor stamps each taggable resource block with a stable yor_trace UUID, which
# Terraform then applies to the deployed resource, so Cortex can tie a cloud
# resource back to the exact block of code. Only yor_trace is used: the git tag
# group would write committer e-mail addresses into cloud tags.
# Yor 0.1.x tries to download whole provider plugins from registry.terraform.io
# to read their schemas; pointing that one command at a dead local proxy makes
# it fall back to its built-in list of taggable types straight away (same result
# for azurerm, and no ~1 GB of provider downloads on every CI run).
YOR      ?= yor
YOR_ARGS := tag -d $(TF_DIR) --tags yor_trace --tag-groups code2cloud --no-color
YOR_ENV  := HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 https_proxy=http://127.0.0.1:9 http_proxy=http://127.0.0.1:9

.PHONY: yor-tag yor-check
yor-tag: ## Add yor_trace tags to any untagged Terraform resource, then terraform fmt
	$(YOR_ENV) $(YOR) $(YOR_ARGS) 2>&1 | grep -v 'failed to install provider'
	terraform -chdir=$(TF_DIR) fmt -recursive

yor-check: ## Fail if a taggable Terraform resource has no yor_trace (run make yor-tag)
	@mkdir -p $(BUILD_DIR)
	@$(YOR_ENV) $(YOR) $(YOR_ARGS) --validate > $(BUILD_DIR)/yor-check.log 2>&1 \
	  || { grep -v 'failed to install provider' $(BUILD_DIR)/yor-check.log; \
	       echo "Untagged resources found: run 'make yor-tag' and commit the result." >&2; exit 1; }
	@echo "yor: every taggable resource carries a yor_trace"

# --- Container image -----------------------------------------------------------
# UPSTREAM_SOURCE=source builds Juice Shop from the submodule (slow, full SBOM
# fidelity); UPSTREAM_SOURCE=image reuses the published upstream image for the
# same release (fast, saves CI minutes).

UPSTREAM_SOURCE ?= source
# Optional CA bundle for TLS-intercepting proxies, e.g. EXTRA_CA=/path/ca.crt
EXTRA_CA        ?=
comma           := ,
VCS_REF         ?= $(shell git rev-parse --short HEAD 2>/dev/null || echo unknown)
IMAGE_TAG       ?= sha-$(VCS_REF)
IMAGE_LOCAL     := bgi-citizen-portal:$(IMAGE_TAG)
IMAGE_REPO_PATH := bgi/cpe/bgi-citizen-portal

.PHONY: submodule image-build image-push sbom placeholders
UPSTREAM_REPO ?= https://github.com/juice-shop/juice-shop.git
UPSTREAM_TAG  ?= v20.5.0

# Submodule in the GitHub monorepo; a pinned shallow clone where the repo has
# no .gitmodules (the GitLab project).
submodule: ## Fetch the pinned upstream Juice Shop source
	@if [[ -f upstream/juice-shop/package.json ]]; then echo "upstream/juice-shop present"; \
	elif git submodule status upstream/juice-shop >/dev/null 2>&1; then git submodule update --init --depth 1 upstream/juice-shop; \
	else git clone -q --depth 1 --branch $(UPSTREAM_TAG) $(UPSTREAM_REPO) upstream/juice-shop; fi

image-build: $(if $(filter source,$(UPSTREAM_SOURCE)),submodule) ## Build the portal image (UPSTREAM_SOURCE=source|image)
	docker buildx build -f Dockerfile.bgi \
	  --build-arg UPSTREAM_SOURCE=$(UPSTREAM_SOURCE) \
	  --build-arg LAB_OWNER=$(LAB_OWNER) \
	  --build-arg VCS_REF=$(VCS_REF) \
	  --build-arg BUILD_DATE=$$(date -u +%Y-%m-%dT%H:%M:%SZ) \
	  $(if $(EXTRA_CA),--secret id=extra_ca$(comma)src=$(EXTRA_CA)) \
	  -t $(IMAGE_LOCAL) --load .

# IMAGE_REPO pushes to any registry you're logged in to (e.g. the GitLab
# Container Registry); empty means the lab ACR via az acr login.
IMAGE_REPO ?=

image-push: ## Push the built image (IMAGE_REPO, else the lab ACR) and print the IMAGE= to deploy
	@if [[ -n "$(IMAGE_REPO)" ]]; then DEST=$(IMAGE_REPO):$(IMAGE_TAG); \
	else ACR=$${ACR_LOGIN_SERVER:-$$($(call tf_out,acr_login_server))}; \
	  [[ -n "$$ACR" && "$$ACR" != null ]] || { echo "no ACR (enable_acr=false): set IMAGE_REPO"; exit 1; }; \
	  az acr login --name "$${ACR%%.*}"; DEST=$$ACR/$(IMAGE_REPO_PATH):$(IMAGE_TAG); fi; \
	docker tag $(IMAGE_LOCAL) $$DEST; \
	docker push $$DEST; \
	mkdir -p $(BUILD_DIR); echo "IMAGE=$$DEST" > $(BUILD_DIR)/image.env; \
	echo "deploy with: make k8s-deploy-all IMAGE=$$DEST"

sbom: $(if $(filter source,$(UPSTREAM_SOURCE)),submodule) ## Export the CycloneDX SBOM to dist/sbom/
	docker buildx build -f Dockerfile.bgi --build-arg UPSTREAM_SOURCE=$(UPSTREAM_SOURCE) \
	  --target sbom --output type=local,dest=dist/sbom .

placeholders: ## Regenerate placeholder art from bgi-portal.yml (needs pillow, pyyaml)
	python3 scripts/make-placeholders.py

# --- DSPM fixtures -------------------------------------------------------------

.PHONY: dspm-deps dspm-preview dspm-seed
dspm-deps: ## Install the seeder's Python dependencies
	python3 -m pip install -r dspm/requirements.txt

dspm-preview: check-owner ## Write the fixtures locally to build/dspm/ (no Azure)
	python3 dspm/seed_fixtures.py --lab-owner $(LAB_OWNER) --out $(BUILD_DIR)/dspm

dspm-seed: check-owner ## Upload fixtures + Blob index tags to the dev/stage/prod accounts
	@mkdir -p $(BUILD_DIR)
	$(call tf_json,k8s_env) > $(BUILD_DIR)/k8s_env.json
	python3 dspm/seed_fixtures.py --lab-owner $(LAB_OWNER) --k8s-env $(BUILD_DIR)/k8s_env.json

# --- Cluster access ------------------------------------------------------------

.PHONY: aks-creds
aks-creds: ## Fetch kubeconfig (Entra auth via kubelogin)
	az aks get-credentials --overwrite-existing \
	  --resource-group "$$($(call tf_out,resource_group_name))" \
	  --name "$$($(call tf_out,aks_name))"
	kubelogin convert-kubeconfig -l azurecli

# --- Kubernetes ----------------------------------------------------------------
# build/<env>/ is a per-operator Kustomize layer generated from Terraform
# outputs on top of the committed, operator-neutral overlays. It is
# gitignored, so the repo never carries anyone's lab_owner or client IDs.

.PHONY: k8s-render
k8s-render: check-owner ## Render build/$(ENV) (ENV=dev|stage|prod)
	@mkdir -p $(BUILD_DIR)/$(ENV)
	@if [[ "$(ENV)" == "dev" && -z "$(strip $(DEV_LB_SOURCE_RANGES))" ]]; then \
	  echo "Could not detect your public IP. Set DEV_LB_SOURCE_RANGES (an empty list would expose dev to the whole internet)."; exit 1; fi
	@CLIENT_ID=$$($(call tf_json,k8s_env) | jq -r '.["$(ENV)"].workload_identity_client'); \
	{ \
	  echo "apiVersion: kustomize.config.k8s.io/v1beta1"; \
	  echo "kind: Kustomization"; \
	  echo "resources: [../../$(K8S_DIR)/overlays/$(ENV)]"; \
	  echo "labels:"; \
	  echo "  - pairs: { lab_owner: $(LAB_OWNER) }"; \
	  echo "    includeTemplates: true"; \
	  echo "patches:"; \
	  echo "  - target: { kind: ServiceAccount, name: sa-bgi-citizen-portal-app }"; \
	  echo "    patch: |-"; \
	  echo "      - op: replace"; \
	  echo "        path: /metadata/annotations/azure.workload.identity~1client-id"; \
	  echo "        value: \"$$CLIENT_ID\""; \
	  if [[ -n "$(REGISTRY_PULL_USER)" ]]; then \
	    echo "  - target: { kind: ServiceAccount, name: sa-bgi-citizen-portal-app }"; \
	    echo "    patch: |-"; \
	    echo "      - op: add"; \
	    echo "        path: /imagePullSecrets"; \
	    echo "        value: [{ name: $(PULL_SECRET_NAME) }]"; \
	  fi; \
	  if [[ "$(ENV)" == "dev" ]]; then \
	    echo "  - target: { kind: Service, name: bgi-citizen-portal }"; \
	    echo "    patch: |-"; \
	    echo "      - op: replace"; \
	    echo "        path: /spec/loadBalancerSourceRanges"; \
	    echo "        value: [$$(echo '$(DEV_LB_SOURCE_RANGES)' | sed 's/[ ,]\+/, /g')]"; \
	  fi; \
	  if [[ -n "$(IMAGE)" ]]; then \
	    echo "images:"; \
	    echo "  - name: docker.io/bkimminich/juice-shop"; \
	    echo "    newName: $${IMAGE%:*}"; \
	    echo "    newTag: $${IMAGE##*:}"; \
	  fi; \
	} > $(BUILD_DIR)/$(ENV)/kustomization.yaml
	@kubectl kustomize $(BUILD_DIR)/$(ENV) > $(BUILD_DIR)/$(ENV)/rendered.yaml
	@echo "rendered $(BUILD_DIR)/$(ENV)/rendered.yaml"

# Private registry without AKS-native auth (e.g. GitLab Container Registry):
# pass REGISTRY_SERVER, REGISTRY_PULL_USER and REGISTRY_PULL_TOKEN (a
# read_registry deploy token) to create a pull secret in each namespace.
REGISTRY_SERVER     ?=
REGISTRY_PULL_USER  ?=
REGISTRY_PULL_TOKEN ?=
PULL_SECRET_NAME    := bgi-registry-pull

.PHONY: k8s-pull-secret
k8s-pull-secret: ## Create the image pull secret in bgi-citizen-portal-$(ENV) (if REGISTRY_PULL_USER is set)
	@if [[ -z "$(REGISTRY_PULL_USER)" ]]; then exit 0; fi; \
	kubectl create namespace bgi-citizen-portal-$(ENV) --dry-run=client -o yaml | kubectl apply -f -; \
	kubectl -n bgi-citizen-portal-$(ENV) create secret docker-registry $(PULL_SECRET_NAME) \
	  --docker-server="$(REGISTRY_SERVER)" --docker-username="$(REGISTRY_PULL_USER)" \
	  --docker-password="$$REGISTRY_PULL_TOKEN" --dry-run=client -o yaml | kubectl apply -f - >/dev/null; \
	echo "pull secret $(PULL_SECRET_NAME) ready in bgi-citizen-portal-$(ENV)"

.PHONY: k8s-dev-secret
k8s-dev-secret: ## dev only: mount the dev storage account key as a Secret (CNAPP attack path)
	@SHARED=$$($(call tf_json,k8s_env) | jq -r '.dev.shared_key_enabled'); \
	if [[ "$$SHARED" != "true" ]]; then echo "enable_cspm_misconfigs=false: skipping dev credential Secret"; exit 0; fi; \
	ACCT=$$($(call tf_json,k8s_env) | jq -r '.dev.storage_account'); \
	KEY=$$(az storage account keys list -g "$$($(call tf_out,resource_group_name))" -n "$$ACCT" --query '[0].value' -o tsv); \
	kubectl create namespace bgi-citizen-portal-dev --dry-run=client -o yaml | kubectl apply -f -; \
	kubectl -n bgi-citizen-portal-dev create secret generic bgi-dev-storage-credentials \
	  --from-literal=AZURE_STORAGE_ACCOUNT="$$ACCT" \
	  --from-literal=AZURE_STORAGE_KEY="$$KEY" \
	  --dry-run=client -o yaml | kubectl apply -f -

.PHONY: k8s-deploy
k8s-deploy: k8s-render ## Apply build/$(ENV) to the cluster
	@if [[ "$(ENV)" == "dev" ]]; then $(MAKE) --no-print-directory k8s-dev-secret; fi
	@$(MAKE) --no-print-directory k8s-pull-secret
	kubectl apply -f $(BUILD_DIR)/$(ENV)/rendered.yaml
	kubectl -n bgi-citizen-portal-$(ENV) rollout status deploy/bgi-citizen-portal --timeout=10m

.PHONY: k8s-deploy-all
k8s-deploy-all: ## Deploy dev, stage and prod
	@for e in $(ENVS); do $(MAKE) --no-print-directory k8s-deploy ENV=$$e; done

.PHONY: k8s-destroy
k8s-destroy: ## Delete all three portal namespaces
	@for e in $(ENVS); do kubectl delete namespace bgi-citizen-portal-$$e --ignore-not-found; done

.PHONY: dev-url
dev-url: ## Print the dev LoadBalancer URL
	@echo "http://$$(kubectl -n bgi-citizen-portal-dev get svc bgi-citizen-portal -o jsonpath='{.status.loadBalancer.ingress[0].ip}')"

# --- One-shot -----------------------------------------------------------------

.PHONY: up down
up: tf-init tf-plan tf-apply aks-creds dspm-seed k8s-deploy-all ## Everything: infra, DSPM fixtures, all three envs
down: ## Tear down namespaces, then infra
	-$(MAKE) --no-print-directory k8s-destroy
	$(MAKE) --no-print-directory tf-destroy

.PHONY: clean
clean: ## Remove generated build/ files
	rm -rf $(BUILD_DIR) $(TF_DIR)/tfplan
