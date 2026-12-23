# -----------------------------------------------------------------------------
# Web VM identity (DCDTI-STD-001 §4.2): over-scoped on purpose in the legacy
# posture, so an internet-exposed VM leads to an identity that can modify the
# SQL VM (CNAPP attack path).
# -----------------------------------------------------------------------------

resource "azurerm_user_assigned_identity" "web_vm" {
  name                = local.names.id_web
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  tags = merge(local.tags, { component = local.component.identity }, {
    yor_trace = "ffd2a40b-5bfd-4c3d-826e-e638edb76f5d"
  })
}

resource "azurerm_role_assignment" "web_vm_rg" {
  scope                = azurerm_resource_group.this.id
  role_definition_name = var.enable_cspm_misconfigs ? "Contributor" : "Reader"
  principal_id         = azurerm_user_assigned_identity.web_vm.principal_id
  principal_type       = "ServicePrincipal"
}
