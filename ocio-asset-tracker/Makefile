# =============================================================================
# OCIO Enterprise IT Asset Tracker (division:ocio / sub_org:plt) - automation targets
#
#   make tf-init tf-plan tf-apply   infrastructure (DCDTI-STD-001 §7.2)
#   make yor-tag / yor-check        code-to-cloud tags
#   make rdp-info                   how to reach the VMs (legacy posture)
# =============================================================================
SHELL := /usr/bin/env bash
.SHELLFLAGS := -eu -o pipefail -c
.DEFAULT_GOAL := help

TF_DIR    := infra/terraform
BUILD_DIR := build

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

# Who may reach the web VM (HTTP, and RDP in the legacy posture): comma-separated
# CIDRs. Default: your public IP.
OPERATOR_SOURCE_RANGES ?= $(shell curl -fsS https://api.ipify.org 2>/dev/null | sed 's|$$|/32|')

export TF_VAR_lab_owner              = $(LAB_OWNER)
export TF_VAR_lab_owner_email        = $(LAB_OWNER_EMAIL)
export TF_VAR_lab_ttl_date           = $(LAB_TTL_DATE)
# "a/32, b/32" (comma or space separated) -> ["a/32","b/32"] for TF_VAR_ lists
comma := ,
empty :=
space := $(empty) $(empty)
tf_list = [$(subst $(space),$(comma),$(patsubst %,"%",$(strip $(subst $(comma),$(space),$(1)))))]
export TF_VAR_operator_source_ranges = $(call tf_list,$(OPERATOR_SOURCE_RANGES))

tf_out = terraform -chdir=$(TF_DIR) output -raw $(1)

.PHONY: help
help: ## Show targets
	@awk 'BEGIN{FS=":.*##"} /^[a-zA-Z0-9_-]+:.*##/{printf "  \033[36m%-20s\033[0m %s\n",$$1,$$2}' $(MAKEFILE_LIST)
	@echo
	@echo "  LAB_OWNER=$(LAB_OWNER)  LAB_TTL_DATE=$(LAB_TTL_DATE)  OPERATOR_SOURCE_RANGES=$(OPERATOR_SOURCE_RANGES)"

.PHONY: check-owner
check-owner:
	@[[ "$(LAB_OWNER)" =~ ^[a-z][a-z0-9-]{0,18}[a-z0-9]$$ ]] || { echo "LAB_OWNER '$(LAB_OWNER)' invalid; pass LAB_OWNER=jane-doe"; exit 1; }

# --- Terraform ---------------------------------------------------------------

.PHONY: tf-init tf-plan tf-apply tf-destroy tf-output
tf-init: ## terraform init
	terraform -chdir=$(TF_DIR) init

tf-plan: check-owner ## terraform plan
	terraform -chdir=$(TF_DIR) plan -out=tfplan

tf-apply: check-owner ## terraform apply the saved plan (run tf-plan first)
	terraform -chdir=$(TF_DIR) apply tfplan

tf-destroy: check-owner ## Destroy the whole stack
	terraform -chdir=$(TF_DIR) destroy

tf-output: ## Show Terraform outputs
	terraform -chdir=$(TF_DIR) output

# --- Yor code-to-cloud tags ---------------------------------------------------------
# Same as the BGI portal: only yor_trace (the git tag group would put committer
# e-mail addresses into cloud tags). Yor 0.1.x tries to download whole provider
# plugins to read their schemas; pointing that one command at a dead local
# proxy makes it use its built-in list of taggable types straight away.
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

# --- Access ----------------------------------------------------------------------

.PHONY: rdp-info
rdp-info: ## Print the web URL and RDP details (password: terraform output -raw admin_password)
	@echo "web:  $$($(call tf_out,web_url))"
	@echo "rdp:  $$($(call tf_out,web_public_ip)):3389  user $$($(call tf_out,admin_username))  (legacy posture only)"

.PHONY: clean
clean: ## Remove generated build/ files and the saved plan
	rm -rf $(BUILD_DIR) $(TF_DIR)/tfplan
