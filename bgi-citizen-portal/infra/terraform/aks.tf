# -----------------------------------------------------------------------------
# Single shared AKS cluster hosting the dev / stage / prod namespaces.
# Azure CNI Overlay + Cilium dataplane (network policy), OIDC issuer and
# Entra Workload Identity, Entra ID auth with Azure RBAC.
# -----------------------------------------------------------------------------

resource "azurerm_kubernetes_cluster" "this" {
  name                = local.names.aks
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  dns_prefix          = local.names.aks_dns_prefix
  node_resource_group = local.names.aks_node_rg
  kubernetes_version  = var.kubernetes_version
  sku_tier            = var.aks_sku_tier

  oidc_issuer_enabled       = true
  workload_identity_enabled = true

  role_based_access_control_enabled = true
  local_account_disabled            = !var.enable_cspm_misconfigs # CSPM finding when enabled

  automatic_upgrade_channel = "patch"
  node_os_upgrade_channel   = "NodeImage"

  azure_active_directory_role_based_access_control {
    tenant_id              = data.azurerm_client_config.current.tenant_id
    azure_rbac_enabled     = true
    admin_group_object_ids = var.aks_admin_group_object_ids
  }

  dynamic "api_server_access_profile" {
    for_each = length(var.api_server_authorized_ip_ranges) > 0 ? [1] : []
    content {
      authorized_ip_ranges = var.api_server_authorized_ip_ranges
    }
  }

  default_node_pool {
    name                        = "systempool"
    temporary_name_for_rotation = "systemtmp"
    vm_size                     = var.aks_node_vm_size
    node_count                  = var.aks_node_count
    vnet_subnet_id              = azurerm_subnet.aks.id
    os_sku                      = "AzureLinux"

    # VMSS tags and Kubernetes node labels carry the same taxonomy (§6.2).
    tags        = merge(local.tags_shared, { component = local.component.platform })
    node_labels = module.taxonomy.labels["shared"]

    upgrade_settings {
      max_surge = "10%"
    }
  }

  # Required block in azurerm 5.x. "Manual" = classic node pools (no Node
  # Auto Provisioning / Karpenter).
  node_provisioning_profile {
    mode = "Manual"
  }

  identity {
    type = "SystemAssigned"
  }

  network_profile {
    network_plugin      = "azure"
    network_plugin_mode = "overlay"
    network_data_plane  = "cilium"
    network_policy      = "cilium"
    pod_cidr            = var.aks_pod_cidr
    service_cidr        = var.aks_service_cidr
    dns_service_ip      = var.aks_dns_service_ip
    load_balancer_sku   = "standard"
    outbound_type       = "loadBalancer"
  }

  tags = merge(local.tags_shared, { component = local.component.platform }, {
    yor_trace = "b83585c1-fdeb-4956-a418-159be5a37520"
  })

  lifecycle {
    ignore_changes = [
      # Managed by the auto-upgrade channel once deployed.
      kubernetes_version,
      default_node_pool[0].orchestrator_version,
    ]
  }
}

# Nodes pull images from ACR with the kubelet identity.
resource "azurerm_role_assignment" "aks_acr_pull" {
  count = var.enable_acr ? 1 : 0

  scope                            = azurerm_container_registry.this[0].id
  role_definition_name             = "AcrPull"
  principal_id                     = azurerm_kubernetes_cluster.this.kubelet_identity[0].object_id
  principal_type                   = "ServicePrincipal"
  skip_service_principal_aad_check = true
}
