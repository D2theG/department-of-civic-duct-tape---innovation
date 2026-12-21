terraform {
  required_version = ">= 1.9"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 5.16"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
  }

  # State: local by default for a first deploy. For shared use, copy
  # backend.hcl.example -> backend.hcl, uncomment the block below and run
  #   terraform init -backend-config=backend.hcl
  # (state storage is owned by ocio/plt per DCDTI-STD-001 §1.1).
  #
  # backend "azurerm" {}
}

provider "azurerm" {
  features {
    storage {
      # Manage storage accounts through ARM only. With default-deny network
      # rules, the data plane is unreachable from CI runners.
      data_plane_available = false
    }
    resource_group {
      # Lab stacks are disposable; let `terraform destroy` remove the RG even
      # if something was created in it out-of-band (e.g. manual-rogue demos).
      prevent_deletion_if_contains_resources = false
    }
  }

  subscription_id = var.subscription_id

  # Use Entra ID (not account keys) for any data-plane calls, so stage/prod
  # storage accounts can run with shared keys disabled.
  storage_use_azuread = true
}
