# -----------------------------------------------------------------------------
# Deployer identity & taxonomy
# -----------------------------------------------------------------------------

variable "subscription_id" {
  description = "Azure subscription to deploy into. Leave null to use ARM_SUBSCRIPTION_ID / az CLI default."
  type        = string
  default     = null
}

variable "lab_owner" {
  description = "Slug of the human or CI runner deploying this stack (DCDTI-STD-001 §2.1). Validated by the taxonomy module."
  type        = string
}

variable "lab_owner_email" {
  description = "Contact for FinOps / reaper notifications (Azure tag only)."
  type        = string
  default     = null
}

variable "lab_ttl_date" {
  description = "Target expiry date for cleanup automation, YYYY-MM-DD. The Makefile defaults this to today + 7 days."
  type        = string
  default     = null
}

variable "location" {
  description = "Azure region. Also used verbatim in the resource group name."
  type        = string
  default     = "eastus2"
}

variable "sec_plane" {
  description = "Optional sec_plane tag: cortex-native | prisma-bridge-eval."
  type        = string
  default     = "cortex-native"
}

# -----------------------------------------------------------------------------
# Lab behaviour toggles
# -----------------------------------------------------------------------------

variable "enable_cspm_misconfigs" {
  description = <<-EOT
    Deliberate posture findings for CSPM/DSPM demos. When true:
      * ACR admin user enabled
      * AKS local (non-Entra) accounts enabled
      * dev storage: allow_nested_items_to_be_public = true and shared keys on
        (the dev pod gets a mounted account-key Secret, see Makefile)
    Set false for a "clean baseline" run.
  EOT
  type        = bool
  default     = true
}

variable "grant_deployer_roles" {
  description = "Grant the identity running Terraform AKS RBAC Cluster Admin, AcrPush, and Blob Data Contributor on the three DSPM accounts (needed by the Makefile / seeder)."
  type        = bool
  default     = true
}

# -----------------------------------------------------------------------------
# Network
# -----------------------------------------------------------------------------

variable "vnet_address_space" {
  description = "VNet CIDR (DCDTI-STD-001 §6.2)."
  type        = string
  default     = "10.42.0.0/16"
}

variable "aks_subnet_prefix" {
  description = "Node subnet. Pods use the overlay pod_cidr, so this only needs room for nodes."
  type        = string
  default     = "10.42.0.0/20"
}

variable "aks_pod_cidr" {
  description = "Azure CNI Overlay pod CIDR (must not overlap the VNet)."
  type        = string
  default     = "192.168.0.0/16"
}

variable "aks_service_cidr" {
  description = "Kubernetes service CIDR (must not overlap the VNet)."
  type        = string
  default     = "172.16.0.0/16"
}

variable "aks_dns_service_ip" {
  description = "Cluster DNS IP, inside aks_service_cidr."
  type        = string
  default     = "172.16.0.10"
}

variable "api_server_authorized_ip_ranges" {
  description = "CIDRs allowed to reach the AKS API server. Empty = open to the internet (Entra auth still required unless local accounts are on)."
  type        = list(string)
  default     = []
}

# -----------------------------------------------------------------------------
# AKS
# -----------------------------------------------------------------------------

variable "kubernetes_version" {
  description = "AKS version, or null for the region default."
  type        = string
  default     = null
}

variable "aks_sku_tier" {
  description = "AKS control-plane tier: Free | Standard."
  type        = string
  default     = "Free"
}

variable "storage_allowed_ip_ranges" {
  description = <<-EOT
    Public IPs / CIDRs allowed through the storage firewalls (operator laptop,
    XSIAM collector egress). Storage accounts default to deny, as tenant
    guardrails such as "Storage accounts should restrict network access"
    often require; the AKS subnet is always allowed via a service endpoint.
  EOT
  type        = list(string)
  default     = []
}

variable "xsiam_collector_ip_ranges" {
  description = <<-EOT
    Comma-separated public IPs / CIDRs of the Cortex XSIAM collector (its
    egress addresses for the tenant's region). Allowed through the firewall
    of the XSIAM checkpoint storage account only, not the citizen filings
    storage. CI sets it from the XSIAM_EGRESS_IPS variable.
  EOT
  type        = string
  default     = ""

  validation {
    condition = startswith(var.xsiam_collector_ip_ranges, "$") || alltrue([
      for r in compact(split(",", replace(var.xsiam_collector_ip_ranges, " ", ""))) : can(cidrhost(strcontains(r, "/") ? r : "${r}/32", 0))
    ])
    error_message = "xsiam_collector_ip_ranges must be comma-separated IPv4 addresses or CIDRs, e.g. 203.0.113.10,198.51.100.0/28."
  }
}

variable "enable_acr" {
  description = <<-EOT
    Create the lab ACR. Set false where tenant policy forces registries
    private (Standard SKU can't be), and use the GitLab Container Registry
    with an imagePullSecret instead (docs/gitlab-cicd.md).
  EOT
  type        = bool
  default     = true
}

variable "use_custom_blob_tag_role" {
  description = <<-EOT
    true: create the narrow "DCDTI Blob Index Tag Writer" custom role.
    false: use built-in Storage Blob Data Owner instead (for tenants at the
    custom role definition limit).
  EOT
  type        = bool
  default     = false
}

variable "aks_node_vm_size" {
  description = "VM size for the single system node pool."
  type        = string
  default     = "Standard_D4s_v5"
}

variable "aks_node_count" {
  description = "Node count for the system pool (4 portal pods + Fluent Bit + XSIAM agent fit on 2 x D4as_v5)."
  type        = number
  default     = 2
}

variable "aks_admin_group_object_ids" {
  description = "Optional Entra group object IDs given cluster-admin (e.g. grp-dcdti-bgi-cpe-shared-platform)."
  type        = list(string)
  default     = []
}

# -----------------------------------------------------------------------------
# CI/CD federation
# -----------------------------------------------------------------------------

variable "cicd_federated_credentials" {
  description = <<-EOT
    OIDC trust entries for id-dcdti-{lab_owner}-bgi-cpe-shared-cicd-oidc.
    Orchestrator-agnostic: GitHub Actions, GitLab, Azure DevOps all work.
    Example (GitHub Actions, environment-scoped):
      [{ name = "gha-main", issuer = "https://token.actions.githubusercontent.com",
         subject = "repo:my-org/dcdti-bgi-citizen-portal:ref:refs/heads/main" }]
  EOT
  type = list(object({
    name    = string
    issuer  = string
    subject = string
  }))
  default = []
}

# -----------------------------------------------------------------------------
# XSIAM Event Hub telemetry
# -----------------------------------------------------------------------------

variable "enable_xsiam_eventhub" {
  description = "Create the Event Hub namespace/hub and route AKS audit + Blob data-plane logs to it."
  type        = bool
  default     = true
}

variable "eventhub_partition_count" {
  description = "Partitions on evh-xsiam-cloud-logs (§6.2)."
  type        = number
  default     = 4
}

variable "eventhub_message_retention_days" {
  description = "Event Hub retention in days (Standard tier: 1-7)."
  type        = number
  default     = 1
}

variable "enable_xsiam_checkpoint_storage" {
  description = "Create a small storage account the XSIAM Event Hub collector can use for consumer checkpoints."
  type        = bool
  default     = true
}
