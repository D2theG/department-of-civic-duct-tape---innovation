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

  # State: local by default. GitLab CI writes backend_override.tf to use the
  # GitLab-managed HTTP backend, the same way as the BGI portal.
}

provider "azurerm" {
  features {
    resource_group {
      # Lab stacks are disposable; let `terraform destroy` remove the RG even
      # if something was created in it out-of-band.
      prevent_deletion_if_contains_resources = false
    }
    virtual_machine {
      # Remove the OS disks with the VMs on destroy.
      delete_os_disk_on_deletion = true
    }
  }

  subscription_id = var.subscription_id
}
