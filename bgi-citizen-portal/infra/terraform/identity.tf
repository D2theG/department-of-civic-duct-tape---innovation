# -----------------------------------------------------------------------------
# Workload identities (DCDTI-STD-001 §4.2)
# -----------------------------------------------------------------------------

# --- Portal pod identities: one per env, federated to the in-namespace SA ----

resource "azurerm_user_assigned_identity" "portal_pod" {
  for_each = local.envs

  name                = "id-dcdti-${local.lo}-bgi-cpe-${each.key}-portal-pod"
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  tags = merge(each.value.tags, { component = local.component.identity }, {
    yor_trace = "0d8c8b3a-17f0-4107-b82b-260763a6c9db"
  })
}

resource "azurerm_federated_identity_credential" "portal_pod" {
  for_each = local.envs

  name                      = "fic-aks-${local.names.k8s_ns_prefix}-${each.key}"
  user_assigned_identity_id = azurerm_user_assigned_identity.portal_pod[each.key].id
  issuer                    = azurerm_kubernetes_cluster.this.oidc_issuer_url
  subject                   = "system:serviceaccount:${local.names.k8s_ns_prefix}-${each.key}:${local.names.k8s_sa}"
  audience                  = ["api://AzureADTokenExchange"]
}

resource "azurerm_role_assignment" "portal_pod_storage" {
  for_each = local.envs

  scope = (each.value.pod_role_scope == "container"
    ? azurerm_storage_container.filings[each.key].id
  : azurerm_storage_account.dspm[each.key].id)
  role_definition_name = each.value.pod_role
  principal_id         = azurerm_user_assigned_identity.portal_pod[each.key].principal_id
  principal_type       = "ServicePrincipal"
}

# --- CI/CD identity: OIDC only, zero client secrets -------------------------

resource "azurerm_user_assigned_identity" "cicd" {
  name                = local.names.id_cicd
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  tags = merge(local.tags_shared, { component = local.component.identity }, {
    yor_trace = "49ca4752-ae9b-41b2-b058-1d828c9f7f02"
  })
}

resource "azurerm_federated_identity_credential" "cicd" {
  for_each = { for c in var.cicd_federated_credentials : c.name => c }

  name                      = each.value.name
  user_assigned_identity_id = azurerm_user_assigned_identity.cicd.id
  issuer                    = each.value.issuer
  subject                   = each.value.subject
  audience                  = ["api://AzureADTokenExchange"]
}

locals {
  cicd_roles = merge(
    var.enable_acr ? { acr_push = { scope = azurerm_container_registry.this[0].id, role = "AcrPush" } } : {},
    {
      aks_user   = { scope = azurerm_kubernetes_cluster.this.id, role = "Azure Kubernetes Service Cluster User Role" }
      aks_writer = { scope = azurerm_kubernetes_cluster.this.id, role = "Azure Kubernetes Service RBAC Writer" }
    },
    # The pipeline also runs the DSPM fixture seeder.
    { for env, _ in local.envs : "blob_${env}" => {
      scope = azurerm_storage_account.dspm[env].id
      role  = "Storage Blob Data Contributor"
    } }
  )
}

resource "azurerm_role_assignment" "cicd" {
  for_each = local.cicd_roles

  scope                = each.value.scope
  role_definition_name = each.value.role
  principal_id         = azurerm_user_assigned_identity.cicd.principal_id
  principal_type       = "ServicePrincipal"
}

# --- Deployer (whoever runs terraform apply) --------------------------------
# Lets the Makefile run kubectl via Entra auth and seed the storage accounts.

locals {
  deployer_roles = var.grant_deployer_roles ? merge(
    {
      aks_admin = { scope = azurerm_kubernetes_cluster.this.id, role = "Azure Kubernetes Service RBAC Cluster Admin" }
      aks_user  = { scope = azurerm_kubernetes_cluster.this.id, role = "Azure Kubernetes Service Cluster User Role" }
    },
    var.enable_acr ? { acr_push = { scope = azurerm_container_registry.this[0].id, role = "AcrPush" } } : {},
    { for env, _ in local.envs : "blob_${env}" => {
      scope = azurerm_storage_account.dspm[env].id
      role  = "Storage Blob Data Contributor"
    } }
  ) : {}
}

resource "azurerm_role_assignment" "deployer" {
  for_each = local.deployer_roles

  scope                = each.value.scope
  role_definition_name = each.value.role
  principal_id         = data.azurerm_client_config.current.object_id
}

# --- Blob index tag writer (DSPM seeder) -------------------------------------
# Storage Blob Data Contributor cannot set Blob index tags; that needs the
# separate tags/write data action. A narrow custom role avoids handing the
# seeder Storage Blob Data Owner (the fallback when use_custom_blob_tag_role = false). Role names are tenant-unique, hence the
# lab_owner + suffix.

resource "azurerm_role_definition" "blob_tag_writer" {
  count = var.use_custom_blob_tag_role ? 1 : 0

  name              = "DCDTI Blob Index Tag Writer (${local.lo}-${local.suffix})"
  scope             = azurerm_resource_group.this.id
  description       = "Read and write Blob index tags (DSPM fixture seeding). Lab ${local.lo}."
  assignable_scopes = [azurerm_resource_group.this.id]

  permissions {
    data_actions = [
      "Microsoft.Storage/storageAccounts/blobServices/containers/blobs/tags/read",
      "Microsoft.Storage/storageAccounts/blobServices/containers/blobs/tags/write",
    ]
  }
}

locals {
  tag_writer_principals = merge(
    { cicd = azurerm_user_assigned_identity.cicd.principal_id },
    var.grant_deployer_roles ? { deployer = data.azurerm_client_config.current.object_id } : {}
  )
  tag_writer_assignments = {
    for pair in setproduct(keys(local.tag_writer_principals), keys(local.envs)) :
    "${pair[0]}_${pair[1]}" => { principal = pair[0], env = pair[1] }
  }
}

resource "azurerm_role_assignment" "blob_tag_writer" {
  for_each = local.tag_writer_assignments

  scope                = azurerm_storage_account.dspm[each.value.env].id
  role_definition_id   = var.use_custom_blob_tag_role ? azurerm_role_definition.blob_tag_writer[0].role_definition_resource_id : null
  role_definition_name = var.use_custom_blob_tag_role ? null : "Storage Blob Data Owner"
  principal_id         = local.tag_writer_principals[each.value.principal]
}
