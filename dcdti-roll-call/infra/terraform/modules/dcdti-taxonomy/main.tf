# -----------------------------------------------------------------------------
# dcdti-taxonomy
#
# Cloud-agnostic helper that turns a deployer's inputs into the DCDTI-STD-001
# rev 1.3 "Core Six" tags (org, division, sub_org, env, criticality,
# lab_owner) plus the secondary operational keys (§2.2), including owned_by. It creates no resources, so the same module
# can be reused by the AWS (bpi) and GCP modules later.
#
# Outputs come in two forms:
#   * azure_tags / aws_tags : may include lab_owner_email ('@' allowed)
#   * labels                : GCP / Kubernetes safe (no lab_owner_email)
# -----------------------------------------------------------------------------

terraform {
  required_version = ">= 1.9"
}

variable "org" {
  description = "The Department (DCDTI-STD-001 §2.1): always dcdti."
  type        = string
  default     = "dcdti"
  validation {
    condition     = var.org == "dcdti"
    error_message = "org must be dcdti."
  }
}

variable "division" {
  description = "Owning office or bureau (DCDTI-STD-001 §2.1)."
  type        = string
  validation {
    condition     = can(regex("^(hq|bgi|bpi|ocio)$", var.division))
    error_message = "division must be one of: hq, bgi, bpi, ocio."
  }
}

variable "sub_org" {
  description = "Owning unit (DCDTI-STD-001 §2.1). Unit codes are unique Department-wide; the unit must belong to var.division."
  type        = string
  validation {
    condition     = can(regex("^(ost|cpe|rpo|oao|sle|fdo|cso|plt)$", var.sub_org))
    error_message = "sub_org must be one of: ost, cpe, rpo, oao, sle, fdo, cso, plt."
  }
  # Parent rule (§1.1): keep this map in step with the spec.
  validation {
    condition = lookup({
      ost = "hq"
      cpe = "bgi", rpo = "bgi", oao = "bgi"
      sle = "bpi", fdo = "bpi"
      cso = "ocio", plt = "ocio"
    }, var.sub_org, "") == var.division
    error_message = "sub_org must belong to division (ost: hq; cpe/rpo/oao: bgi; sle/fdo: bpi; cso/plt: ocio)."
  }
}

variable "lab_owner" {
  description = "Normalized slug of the human or CI runner deploying this stack."
  type        = string
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{0,18}[a-z0-9]$", var.lab_owner))
    error_message = "lab_owner must match ^[a-z][a-z0-9-]{0,18}[a-z0-9]$ (2-20 chars, lowercase, hyphens allowed inside)."
  }
}

variable "app" {
  description = "Canonical application slug (DCDTI-STD-001 §2.2), or null."
  type        = string
  default     = null
  validation {
    condition     = var.app == null || can(regex("^[a-z0-9_-]+$", var.app))
    error_message = "app must be lowercase ^[a-z0-9_-]+$."
  }
}

variable "lab_owner_email" {
  description = "Routable FinOps / reaper contact. Only emitted on providers that allow '@' in tag values."
  type        = string
  default     = null
}

variable "lab_ttl_date" {
  description = "Target expiry date (YYYY-MM-DD) for cleanup automation, or null."
  type        = string
  default     = null
  validation {
    condition     = var.lab_ttl_date == null || can(regex("^\\d{4}-\\d{2}-\\d{2}$", var.lab_ttl_date))
    error_message = "lab_ttl_date must be YYYY-MM-DD."
  }
}

variable "managed_by" {
  description = "managed_by tag value (terraform | kustomize | manual-rogue)."
  type        = string
  default     = "terraform"
}

variable "sec_plane" {
  description = "Optional sec_plane tag (cortex-native | prisma-bridge-eval), or null."
  type        = string
  default     = null
  validation {
    condition     = var.sec_plane == null || contains(["cortex-native", "prisma-bridge-eval"], coalesce(var.sec_plane, "x"))
    error_message = "sec_plane must be cortex-native or prisma-bridge-eval."
  }
}

locals {
  # Deterministic env -> criticality binding (§2.1). "shared" = foundation
  # resources, which inherit prod / high.
  tiers = {
    shared = { env = "prod", criticality = "high" }
    dev    = { env = "dev", criticality = "low" }
    stage  = { env = "stage", criticality = "medium" }
    prod   = { env = "prod", criticality = "high" }
  }

  optional_common = { for k, v in {
    app          = var.app
    lab_ttl_date = var.lab_ttl_date
    managed_by   = var.managed_by
    sec_plane    = var.sec_plane
  } : k => v if v != null }

  labels = { for tier, t in local.tiers : tier => merge(local.optional_common, {
    org         = var.org
    division    = var.division
    sub_org     = var.sub_org
    owned_by    = var.sub_org # XSIAM reads owned_by into the asset Owners field (§2.2)
    env         = t.env
    criticality = t.criticality
    lab_owner   = var.lab_owner
  }) }

  email_tag = var.lab_owner_email == null ? {} : { lab_owner_email = var.lab_owner_email }

  azure_tags = { for tier, l in local.labels : tier => merge(l, local.email_tag) }
}

output "labels" {
  description = "Per-tier (shared/dev/stage/prod) labels safe for GCP and Kubernetes."
  value       = local.labels
}

output "azure_tags" {
  description = "Per-tier (shared/dev/stage/prod) Azure ARM tags."
  value       = local.azure_tags
}

output "aws_tags" {
  description = "Per-tier AWS tags (same shape as azure_tags)."
  value       = local.azure_tags
}

output "core_keys" {
  description = "The mandatory taxonomy keys (Core Six), e.g. for policy assignments."
  value       = ["org", "division", "sub_org", "env", "criticality", "lab_owner"]
}

output "tiers" {
  description = "env/criticality per tier."
  value       = local.tiers
}
