# -----------------------------------------------------------------------------
# Cortex XSIAM cloud-log path (DCDTI-STD-001 §4.4 item 3, §6.4):
#   AKS audit (kube-audit-admin, guard) + Blob StorageRead/Write/Delete
#     -> Diagnostic Settings -> Event Hub -> XSIAM Azure Event Hub collector
# -----------------------------------------------------------------------------

locals {
  xsiam_tags = merge(module.taxonomy_soc.azure_tags["shared"], { data_class = "audit-telemetry" })
}

resource "azurerm_eventhub_namespace" "xsiam" {
  count = var.enable_xsiam_eventhub ? 1 : 0

  name                = local.names.evhns
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  sku                 = "Standard" # Basic tier cannot host a custom consumer group
  capacity            = 1
  minimum_tls_version = "1.2"

  # SAS is required by Diagnostic Settings and (today) by most SIEM
  # Event Hub collectors.
  local_authentication_enabled = true

  tags = local.xsiam_tags
}

resource "azurerm_eventhub" "cloud_logs" {
  count = var.enable_xsiam_eventhub ? 1 : 0

  name              = local.names.evh
  namespace_id      = azurerm_eventhub_namespace.xsiam[0].id
  partition_count   = var.eventhub_partition_count
  message_retention = var.eventhub_message_retention_days
}

resource "azurerm_eventhub_consumer_group" "xsiam" {
  count = var.enable_xsiam_eventhub ? 1 : 0

  name                = local.names.evh_cg
  namespace_name      = azurerm_eventhub_namespace.xsiam[0].name
  eventhub_name       = azurerm_eventhub.cloud_logs[0].name
  resource_group_name = azurerm_resource_group.this.name
}

# Diagnostic Settings need a namespace rule with Manage + Send + Listen.
resource "azurerm_eventhub_namespace_authorization_rule" "diagnostics" {
  count = var.enable_xsiam_eventhub ? 1 : 0

  name                = "rule-azure-diagnostics"
  namespace_name      = azurerm_eventhub_namespace.xsiam[0].name
  resource_group_name = azurerm_resource_group.this.name
  listen              = true
  send                = true
  manage              = true
}

# Listen-only rule for the XSIAM collector's connection string.
resource "azurerm_eventhub_namespace_authorization_rule" "xsiam_listen" {
  count = var.enable_xsiam_eventhub ? 1 : 0

  name                = "rule-cortex-xsiam-listen"
  namespace_name      = azurerm_eventhub_namespace.xsiam[0].name
  resource_group_name = azurerm_resource_group.this.name
  listen              = true
  send                = false
  manage              = false
}

# Identity named in §4.2. Kept for collectors that support Entra auth; it
# only helps if the collector can actually assume it (see README open items).
resource "azurerm_user_assigned_identity" "xsiam_eh" {
  count = var.enable_xsiam_eventhub ? 1 : 0

  name                = local.names.id_xsiam_eh
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  tags                = module.taxonomy_soc.azure_tags["shared"]
}

resource "azurerm_role_assignment" "xsiam_eh_receiver" {
  count = var.enable_xsiam_eventhub ? 1 : 0

  scope                = azurerm_eventhub.cloud_logs[0].id
  role_definition_name = "Azure Event Hubs Data Receiver"
  principal_id         = azurerm_user_assigned_identity.xsiam_eh[0].principal_id
  principal_type       = "ServicePrincipal"
}

# Checkpoint store for the collector's consumer offsets.
resource "azurerm_storage_account" "xsiam_checkpoint" {
  count = var.enable_xsiam_eventhub && var.enable_xsiam_checkpoint_storage ? 1 : 0

  name                            = local.names.xsiam_ckpt
  location                        = azurerm_resource_group.this.location
  resource_group_name             = azurerm_resource_group.this.name
  account_kind                    = "StorageV2"
  account_tier                    = "Standard"
  account_replication_type        = "LRS"
  min_tls_version                 = "TLS1_2"
  allow_nested_items_to_be_public = false
  # Most Event Hub collectors take a storage connection string for checkpoints.
  shared_access_key_enabled = true

  tags = local.xsiam_tags
}

# --- Diagnostic Settings ----------------------------------------------------

resource "azurerm_monitor_diagnostic_setting" "aks" {
  count = var.enable_xsiam_eventhub ? 1 : 0

  name                           = "diag-xsiam-eventhub"
  target_resource_id             = azurerm_kubernetes_cluster.this.id
  eventhub_name                  = azurerm_eventhub.cloud_logs[0].name
  eventhub_authorization_rule_id = azurerm_eventhub_namespace_authorization_rule.diagnostics[0].id

  enabled_log { category = "kube-audit-admin" }
  enabled_log { category = "guard" }
}

resource "azurerm_monitor_diagnostic_setting" "blob" {
  for_each = var.enable_xsiam_eventhub ? local.envs : {}

  name                           = "diag-xsiam-eventhub"
  target_resource_id             = "${azurerm_storage_account.dspm[each.key].id}/blobServices/default"
  eventhub_name                  = azurerm_eventhub.cloud_logs[0].name
  eventhub_authorization_rule_id = azurerm_eventhub_namespace_authorization_rule.diagnostics[0].id

  enabled_log { category = "StorageRead" }
  enabled_log { category = "StorageWrite" }
  enabled_log { category = "StorageDelete" }
}
