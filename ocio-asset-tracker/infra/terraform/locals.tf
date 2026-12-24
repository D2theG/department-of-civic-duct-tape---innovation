data "azurerm_client_config" "current" {}

module "taxonomy" {
  source = "./modules/dcdti-taxonomy"

  division        = "ocio" # DCDTI-STD-001 rev 1.3; org defaults to dcdti
  sub_org         = "plt"
  app             = "ocio-asset-tracker"
  lab_owner       = var.lab_owner
  lab_owner_email = var.lab_owner_email
  lab_ttl_date    = var.lab_ttl_date
  sec_plane       = var.sec_plane
}

locals {
  lo = var.lab_owner

  # One environment (prod / high, DCDTI-STD-001 §7.2). Shared resources use
  # the same tier, so both come from the "prod" tag set.
  tags = module.taxonomy.azure_tags["prod"]

  # component tag (DCDTI-STD-001 §2.2): what a resource does inside the app.
  component = {
    platform   = "platform"   # RG, network, public IP
    compute    = "compute"    # web VM (application tier)
    identity   = "identity"   # managed identities
    data_store = "data-store" # SQL VM and database
  }

  names = {
    rg       = "rg-dcdti-${local.lo}-ocio-plt-${var.location}"
    vnet     = "vnet-dcdti-${local.lo}-ocio-plt"
    snet_web = "snet-web"
    snet_dat = "snet-data"
    nsg_web  = "nsg-dcdti-${local.lo}-ocio-web"
    nsg_data = "nsg-dcdti-${local.lo}-ocio-data"
    pip_web  = "pip-dcdti-${local.lo}-ocio-web"
    vm_web   = "vm-dcdti-${local.lo}-ocio-web"
    vm_sql   = "vm-dcdti-${local.lo}-ocio-sql"
    id_web   = "id-dcdti-${local.lo}-ocio-plt-prod-web-vm"
  }

  # SQL login the app uses (created by the SQL IaaS Agent; sysadmin, which is
  # itself a legacy-posture finding).
  sql_login = "assettracker"

  # Windows computer names: 15 characters at most (DCDTI-STD-001 §7.2).
  computer_names = {
    web = "ASTWEB01"
    sql = "ASTSQL01"
  }
}
