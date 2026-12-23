# -----------------------------------------------------------------------------
# Placement
# -----------------------------------------------------------------------------
variable "region" {
  description = "AWS region. Any region with EKS and CodeCommit works; CodeBuild passes its own region."
  type        = string
  default     = "us-east-2"
}

# -----------------------------------------------------------------------------
# Taxonomy (DCDTI-STD-001 §2)
# -----------------------------------------------------------------------------
variable "lab_owner" {
  description = "Normalized lab owner slug."
  type        = string
}

variable "lab_owner_email" {
  description = "lab_owner_email tag (FinOps / reaper contact)."
  type        = string
  default     = null
}

variable "lab_ttl_date" {
  description = "lab_ttl_date tag (YYYY-MM-DD)."
  type        = string
  default     = null
}

variable "sec_plane" {
  description = "Optional sec_plane tag: cortex-native | prisma-bridge-eval."
  type        = string
  default     = "cortex-native"
}

# -----------------------------------------------------------------------------
# Access and posture (DCDTI-STD-001 §8.3)
# -----------------------------------------------------------------------------
variable "operator_source_ranges" {
  description = "CIDRs allowed to reach the Roll Call load balancer. Empty = nobody (the ALB is created but its listener allows no source)."
  type        = list(string)
  default     = []
  validation {
    condition     = alltrue([for c in var.operator_source_ranges : can(cidrhost(c, 0))])
    error_message = "operator_source_ranges must be CIDRs, e.g. 203.0.113.7/32."
  }
}

variable "eks_admin_principals" {
  description = "IAM role/user ARNs given cluster-admin through EKS access entries (for kubectl). The pipeline's build role is always admin."
  type        = list(string)
  default     = []
}

variable "kubernetes_version" {
  description = "EKS Kubernetes version, or null for the region's current default."
  type        = string
  default     = null
}

variable "node_instance_type" {
  description = "Managed node group instance type."
  type        = string
  default     = "t3.large"
}

variable "node_count" {
  description = "Managed node group size."
  type        = number
  default     = 2
}
