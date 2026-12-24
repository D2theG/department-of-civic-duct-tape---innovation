# -----------------------------------------------------------------------------
# DSPM layer: one storage account per environment so ARM tags slice cleanly by
# env / criticality (DCDTI-STD-001 §4.3, §6.2). Fixture seeding (CSV / JSON /
# SQLite + Blob index tags) is a separate step, not Terraform.
# -----------------------------------------------------------------------------

locals {
  # Storage IP rules take bare addresses for single hosts, not /32 or /31.
  storage_ip_rules = [for r in var.storage_allowed_ip_ranges : trimsuffix(r, "/32")]
  # Azure storage IP rules take plain IPs, not /32 (or /31) ranges.
  # An unset CI variable can arrive as the literal "${XSIAM_EGRESS_IPS}": ignore it.
  xsiam_collector_ip_list  = startswith(var.xsiam_collector_ip_ranges, "$") ? [] : compact(split(",", replace(var.xsiam_collector_ip_ranges, " ", "")))
  xsiam_collector_ip_rules = [for r in local.xsiam_collector_ip_list : trimsuffix(r, "/32")]
}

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

  # Default deny, with the operator / collector IPs and the AKS subnet allowed.
  network_rules {
    default_action             = "Deny"
    bypass                     = ["AzureServices", "Logging", "Metrics"]
    ip_rules                   = local.storage_ip_rules
    virtual_network_subnet_ids = [azurerm_subnet.aks.id]
  }

  tags = merge(each.value.tags, { data_class = "citizen-pii-synthetic", component = local.component.data_store }, {
    yor_trace = "e0786b7d-1658-40be-bccc-1800243e4608"
  })
}

resource "azurerm_storage_container" "filings" {
  for_each = local.envs

  name                  = local.names.blob_container
  storage_account_id    = azurerm_storage_account.dspm[each.key].id
  container_access_type = "private"

  metadata = {
    org         = "dcdti"
    division    = "bgi"
    sub_org     = "cpe"
    env         = each.value.tags["env"]
    criticality = each.value.tags["criticality"]
    lab_owner   = local.lo
  }
}
