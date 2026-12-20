output "resource_group_name" {
  value = azurerm_resource_group.this.name
}

output "location" {
  value = azurerm_resource_group.this.location
}

output "lab_owner" {
  value = var.lab_owner
}

output "suffix" {
  value = local.suffix
}

output "acr_name" {
  value = azurerm_container_registry.this.name
}

output "acr_login_server" {
  value = azurerm_container_registry.this.login_server
}

output "aks_name" {
  value = azurerm_kubernetes_cluster.this.name
}

output "aks_oidc_issuer_url" {
  value = azurerm_kubernetes_cluster.this.oidc_issuer_url
}

output "cicd_identity_client_id" {
  description = "Use as AZURE_CLIENT_ID in the pipeline's OIDC login."
  value       = azurerm_user_assigned_identity.cicd.client_id
}

output "tenant_id" {
  value = data.azurerm_client_config.current.tenant_id
}

output "subscription_id" {
  value = data.azurerm_client_config.current.subscription_id
}

# Consumed by the Makefile to render the per-operator Kustomize layer.
output "k8s_env" {
  description = "Per-env values for Kustomize: namespace, workload identity client ID, storage account."
  value = { for env, e in local.envs : env => {
    namespace                = "${local.names.k8s_ns_prefix}-${env}"
    service_account          = local.names.k8s_sa
    workload_identity_client = azurerm_user_assigned_identity.portal_pod[env].client_id
    storage_account          = azurerm_storage_account.dspm[env].name
    storage_container        = local.names.blob_container
    shared_key_enabled       = e.shared_key_enabled
  } }
}

output "taxonomy_lookup" {
  description = "Rows for the XSIAM bgi_taxonomy_lookup dataset (resource_key -> Core Five)."
  value = concat(
    [for env, e in local.envs : merge({ resource_key = "${azurerm_kubernetes_cluster.this.name}/${local.names.k8s_ns_prefix}-${env}" },
    { for k in module.taxonomy.core_five_keys : k => e.tags[k] })],
    [for env, e in local.envs : merge({ resource_key = azurerm_storage_account.dspm[env].name },
    { for k in module.taxonomy.core_five_keys : k => e.tags[k] })],
  )
}

output "eventhub" {
  value = var.enable_xsiam_eventhub ? {
    namespace            = azurerm_eventhub_namespace.xsiam[0].name
    eventhub             = azurerm_eventhub.cloud_logs[0].name
    consumer_group       = azurerm_eventhub_consumer_group.xsiam[0].name
    listen_rule_name     = azurerm_eventhub_namespace_authorization_rule.xsiam_listen[0].name
    checkpoint_storage   = try(azurerm_storage_account.xsiam_checkpoint[0].name, null)
    receiver_mi_clientid = azurerm_user_assigned_identity.xsiam_eh[0].client_id
  } : null
}

output "xsiam_eventhub_connection_string" {
  description = "Listen-only connection string for the XSIAM Event Hub collector. `terraform output -raw xsiam_eventhub_connection_string`"
  value       = var.enable_xsiam_eventhub ? azurerm_eventhub_namespace_authorization_rule.xsiam_listen[0].primary_connection_string : null
  sensitive   = true
}
