# Roll Call (dcdti / hq) - local helpers. The real pipeline is CodePipeline
# (ci/pipeline.yaml); these targets are for bootstrap, checks and debugging.
#
#   make bootstrap          one-time AWS setup (needs LAB_OWNER etc., see README)
#   make push               publish this folder to CodeCommit main (starts the pipeline)
#   make check              terraform fmt/validate/test, overlay fit, script syntax
#   make overlay            clone pinned Unguard and apply the Roll Call branding
#   make kubeconfig         kubectl access to the cluster (needs AWS credentials)
#   make yor-tag / yor-check

TF_DIR    := infra/terraform
TERRAFORM ?= terraform
YOR       ?= yor
AWS_REGION ?= us-east-2
export AWS_REGION

.PHONY: bootstrap push check tf-check overlay kubeconfig yor-tag yor-check clean

bootstrap:
	scripts/bootstrap-aws.sh

push:
	scripts/push-to-codecommit.sh

check: tf-check overlay
	bash -n ci/*.sh scripts/*.sh
	@echo "all checks passed"

tf-check:
	$(TERRAFORM) -chdir=$(TF_DIR) fmt -check -recursive
	$(TERRAFORM) -chdir=$(TF_DIR) init -backend=false -input=false >/dev/null
	$(TERRAFORM) -chdir=$(TF_DIR) validate
	$(TERRAFORM) -chdir=$(TF_DIR) test

overlay:
	ci/fetch-upstream.sh
	python3 overlays/roll-call/apply.py upstream/unguard/src/frontend-nextjs

kubeconfig:
	aws eks update-kubeconfig --region $(AWS_REGION) --name eks-dcdti-$(LAB_OWNER)-roll-call

# Only yor_trace, as in the other DCDTI apps.
YOR_ARGS := tag -d $(TF_DIR) --tags yor_trace --tag-groups code2cloud --skip-dirs $(TF_DIR)/.terraform --no-color

yor-tag:
	$(YOR) $(YOR_ARGS)

yor-check:
	$(YOR) $(YOR_ARGS)
	git diff --exit-code -- $(TF_DIR)

clean:
	rm -rf upstream $(TF_DIR)/.terraform $(TF_DIR)/tfplan
