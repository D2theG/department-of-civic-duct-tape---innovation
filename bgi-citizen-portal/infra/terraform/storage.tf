# -----------------------------------------------------------------------------
# DSPM layer: one storage account per environment so ARM tags slice cleanly by
# env / criticality (DCDTI-STD-001 §4.3, §6.2). Fixture seeding (CSV / JSON /
# SQLite + Blob index tags) is a separate step, not Terraform.
# -----------------------------------------------------------------------------

resource "azurerm_storage_account" "dspm" {
  for_each = local.envs

  name                     = each.value.storage_name
  location                 = azurerm_resource_group.this.location
  resource_group_name      = azurerm_resource_group.this.name
  account_kind             = "StorageV2"
  account_tier             = "Standard"
  account_replication_type = "LRS"
  min_tls_version          = "TLS1_2"

  allow_nested_items_to_be_public = each.value.public_nested_blobs
  shared_access_key_enabled       = each.value.shared_key_enabled
  default_to_oauth_authentication = true

  tags = merge(each.value.tags, { data_class = "citizen-pii-synthetic" })
}

resource "azurerm_storage_container" "filings" {
  for_each = local.envs

  name                  = local.names.blob_container
  storage_account_id    = azurerm_storage_account.dspm[each.key].id
  container_access_type = "private"

  metadata = {
    org         = "bgi"
    sub_org     = "cpe"
    env         = each.value.tags["env"]
    criticality = each.value.tags["criticality"]
    lab_owner   = local.lo
  }
}
