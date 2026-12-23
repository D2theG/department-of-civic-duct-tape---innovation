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
  description = "Target expiry date for cleanup automation, YYYY-MM-DD."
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
# Posture (DCDTI-STD-001 §7.3)
# -----------------------------------------------------------------------------

variable "enable_cspm_misconfigs" {
  description = <<-EOT
    Legacy posture for CSPM / CNAPP demos. When true:
      * RDP (3389) open on the web VM to operator_source_ranges
      * OS patching manual, automatic updates off, on both VMs
      * web VM identity has Contributor on the resource group (attack path)
    Set false for the hardened posture.
  EOT
  type        = bool
  default     = true
}

variable "encryption_at_host" {
  description = "Encryption at host on both VMs (hardened posture). Needs the EncryptionAtHost feature registered on the subscription, so it is off by default."
  type        = bool
  default     = false
}

variable "operator_source_ranges" {
  description = "CIDRs allowed to reach the web VM over HTTP (and RDP when misconfigs are on), e.g. [\"203.0.113.7/32\"]. Empty = no inbound access from the internet."
  type        = list(string)
  default     = []
}

# -----------------------------------------------------------------------------
# Network
# -----------------------------------------------------------------------------

variable "vnet_address_space" {
  description = "VNet CIDR (DCDTI-STD-001 §7.2). Kept apart from the BGI VNet (10.42.0.0/16)."
  type        = string
  default     = "10.43.0.0/16"
}

variable "web_subnet_prefix" {
  description = "Web tier subnet."
  type        = string
  default     = "10.43.1.0/24"
}

variable "data_subnet_prefix" {
  description = "Data tier subnet (SQL VM)."
  type        = string
  default     = "10.43.2.0/24"
}

# -----------------------------------------------------------------------------
# Virtual machines
# -----------------------------------------------------------------------------

variable "admin_username" {
  description = "Local administrator on both VMs. The password is generated and kept in Terraform state."
  type        = string
  default     = "tapeadmin"
}

variable "web_vm_size" {
  description = "Web VM size."
  type        = string
  default     = "Standard_D2s_v5"
}

variable "sql_vm_size" {
  description = "SQL VM size. SQL Server needs at least 2 vCPUs and 4 GiB."
  type        = string
  default     = "Standard_D2s_v5"
}

variable "web_image" {
  description = "Web VM image: Windows Server 2022 Datacenter: Azure Edition (Gen2)."
  type = object({
    publisher = string
    offer     = string
    sku       = string
    version   = string
  })
  default = {
    publisher = "MicrosoftWindowsServer"
    offer     = "WindowsServer"
    sku       = "2022-datacenter-azure-edition"
    version   = "latest"
  }
}

variable "sql_image" {
  description = "SQL VM image: SQL Server 2022 Developer on Windows Server 2022 (Gen2)."
  type = object({
    publisher = string
    offer     = string
    sku       = string
    version   = string
  })
  default = {
    publisher = "MicrosoftSQLServer"
    offer     = "sql2022-ws2022"
    sku       = "sqldev-gen2"
    version   = "latest"
  }
}
