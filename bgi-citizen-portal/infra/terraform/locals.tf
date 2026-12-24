data "azurerm_client_config" "current" {}

# 6-char suffix for globally unique names (ACR, storage, Event Hub).
resource "random_string" "suffix" {
  length  = 6
  lower   = true
  upper   = false
  numeric = true
  special = false
}

module "taxonomy" {
  source = "./modules/dcdti-taxonomy"

  division        = "bgi" # DCDTI-STD-001 rev 1.3; org defaults to dcdti
  sub_org         = "cpe"
  app             = "bgi-citizen-portal"
  lab_owner       = var.lab_owner
  lab_owner_email = var.lab_owner_email
  lab_ttl_date    = var.lab_ttl_date
  sec_plane       = var.sec_plane
}

# Telemetry plumbing is operated by Cyber & Sticky Operations (ocio/cso), but
# in this stack it only carries the portal's logs, so it belongs to the
# bgi-citizen-portal app: division/sub_org say who runs it, app says what it serves,
# component says what it does. If another app's stack ever shares this Event
# Hub, switch app back to "xsiam-telemetry".
module "taxonomy_soc" {
  source = "./modules/dcdti-taxonomy"

  division        = "ocio"
  sub_org         = "cso"
  app             = "bgi-citizen-portal"
  lab_owner       = var.lab_owner
  lab_owner_email = var.lab_owner_email
  lab_ttl_date    = var.lab_ttl_date
  sec_plane       = var.sec_plane
}

locals {
  lo     = var.lab_owner
  suffix = random_string.suffix.result
  app    = "bgi-citizen-portal"

  tags_shared = module.taxonomy.azure_tags["shared"]

  # component tag (DCDTI-STD-001 §2.2): what a resource does inside the app.
  # Mirrors the Kubernetes app.kubernetes.io/component label.
  component = {
    platform   = "platform"        # RG, network, cluster, registry
    identity   = "identity"        # managed identities
    data_store = "data-store"      # DSPM storage accounts
    telemetry  = "xsiam-telemetry" # Event Hub namespace, checkpoint storage
  }

  # Per-environment posture gradient (DCDTI-STD-001 §6.3). Everything
  # env-specific in Azure hangs off this map.
  envs = {
    dev = {
      tags                = module.taxonomy.azure_tags["dev"]
      storage_name        = "stbgicpedev${local.suffix}"
      public_nested_blobs = var.enable_cspm_misconfigs
      shared_key_enabled  = var.enable_cspm_misconfigs
      # Over-scoped on purpose: CNAPP attack path pod -> citizen PII.
      pod_role       = "Storage Blob Data Contributor"
      pod_role_scope = "account"
    }
    stage = {
      tags                = module.taxonomy.azure_tags["stage"]
      storage_name        = "stbgicpestage${local.suffix}"
      public_nested_blobs = false
      shared_key_enabled  = false
      pod_role            = "Storage Blob Data Reader"
      pod_role_scope      = "account"
    }
    prod = {
      tags                = module.taxonomy.azure_tags["prod"]
      storage_name        = "stbgicpeprod${local.suffix}"
      public_nested_blobs = false
      shared_key_enabled  = false
      # Least privilege: read-only, container-scoped, no write path at all.
      pod_role       = "Storage Blob Data Reader"
      pod_role_scope = "container"
    }
  }

  names = {
    rg             = "rg-dcdti-${local.lo}-bgi-cpe-${var.location}"
    aks_node_rg    = "rg-dcdti-${local.lo}-bgi-cpe-${var.location}-aksnodes"
    vnet           = "vnet-dcdti-${local.lo}-bgi-cpe"
    aks_subnet     = "snet-aks-workloads"
    acr            = "acrdcdtibgi${local.suffix}"
    aks            = "aks-dcdti-${local.lo}-bgi"
    aks_dns_prefix = "bgi-${local.lo}"
    evhns          = "evhns-dcdti-${local.lo}-xsiam-${local.suffix}"
    evh            = "evh-xsiam-cloud-logs"
    evh_cg         = "cg-cortex-xsiam"
    xsiam_ckpt     = "stdcdtixsiam${local.suffix}"
    id_cicd        = "id-dcdti-${local.lo}-bgi-cpe-shared-cicd-oidc"
    blob_container = "bgi-citizen-filings"
    k8s_sa         = "sa-${local.app}-app"
    k8s_ns_prefix  = local.app
  }
}
