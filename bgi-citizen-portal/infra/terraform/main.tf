# -----------------------------------------------------------------------------
# Shared tier: resource group, network, registry  (DCDTI-STD-001 §6.2)
# -----------------------------------------------------------------------------

resource "azurerm_resource_group" "this" {
  name     = local.names.rg
  location = var.location
  tags     = local.tags_shared
}

resource "azurerm_virtual_network" "this" {
  name                = local.names.vnet
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  address_space       = [var.vnet_address_space]
  tags                = local.tags_shared
}

resource "azurerm_subnet" "aks" {
  name                 = local.names.aks_subnet
  resource_group_name  = azurerm_resource_group.this.name
  virtual_network_name = azurerm_virtual_network.this.name
  address_prefixes     = [var.aks_subnet_prefix]
  # Lets AKS nodes and pods reach the default-deny storage accounts.
  service_endpoint {
    service = "Microsoft.Storage"
  }
}

resource "azurerm_container_registry" "this" {
  count = var.enable_acr ? 1 : 0

  name                = local.names.acr
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  sku                 = "Standard"
  admin_enabled       = var.enable_cspm_misconfigs # CSPM finding when true
  # azurerm 5.x defaults this to false, which Standard does not support.
  public_network_access_enabled = true
  tags                          = local.tags_shared
}

# -----------------------------------------------------------------------------
# Azure Policy: audit (not deny) the Core Five tags on everything in the RG.
# Uses the built-in "Require a tag on resources" definition with
# enforce = false, so it reports non-compliance without blocking deploys.
# -----------------------------------------------------------------------------

data "azurerm_policy_definition" "require_tag" {
  display_name = "Require a tag on resources"
}

resource "azurerm_resource_group_policy_assignment" "audit_tag" {
  for_each = toset(module.taxonomy.core_five_keys)

  name                 = "audit-tag-${each.key}"
  display_name         = "DCDTI audit: required tag '${each.key}'"
  resource_group_id    = azurerm_resource_group.this.id
  policy_definition_id = data.azurerm_policy_definition.require_tag.id
  enforce              = false

  parameters = jsonencode({
    tagName = { value = each.key }
  })

  non_compliance_message {
    content = "DCDTI-STD-001 §2.1: every resource must carry the '${each.key}' tag."
  }
}
