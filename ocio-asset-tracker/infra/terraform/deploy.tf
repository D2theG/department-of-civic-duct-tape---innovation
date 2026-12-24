#######################################
# App and database deploy (DCDTI-STD-001 §7.1)
#
# Azure managed Run Command executes scripts/deploy-sql.ps1 on the SQL VM and
# scripts/deploy-web.ps1 on the web VM. Terraform embeds db/seed/*.sql and
# app/ in the scripts (text gzip+base64, images base64), so a change to any of
# them changes the script and the next apply re-runs it. The SQL password goes
# from state to the VM as a protected parameter and never reaches a CI log.
# Re-running the SQL script recreates the database from the seed. Tag-only
# changes are ignored on both Run Commands (lifecycle below).
#######################################

locals {
  repo_root      = "${path.module}/../.."
  binary_ext     = ["png", "ico", "jpg", "gif"]
  app_files      = sort(fileset("${local.repo_root}/app", "**"))
  app_text_files = [for f in local.app_files : f if !contains(local.binary_ext, lower(element(split(".", f), length(split(".", f)) - 1)))]
  app_bin_files  = [for f in local.app_files : f if !contains(local.app_text_files, f)]

  app_payload = jsonencode({
    text   = { for f in local.app_text_files : f => base64gzip(file("${local.repo_root}/app/${f}")) }
    binary = { for f in local.app_bin_files : f => filebase64("${local.repo_root}/app/${f}") }
  })
  seed_payload = jsonencode({
    text   = { for f in sort(fileset("${local.repo_root}/db/seed", "*.sql")) : f => base64gzip(file("${local.repo_root}/db/seed/${f}")) }
    binary = {}
  })

  # Content hash shown in the app footer: changes only when the app changes.
  app_build_ref = substr(sha256(local.app_payload), 0, 12)

  sql_deploy_script = replace(file("${local.repo_root}/scripts/deploy-sql.ps1"), "# __PAYLOAD__", "$Payload = '${local.seed_payload}'")
  web_deploy_script = replace(file("${local.repo_root}/scripts/deploy-web.ps1"), "# __PAYLOAD__", "$Payload = '${local.app_payload}'")
}

resource "azurerm_virtual_machine_run_command" "sql_seed" {
  name               = "deploy-asset-tracker-db"
  location           = azurerm_resource_group.this.location
  virtual_machine_id = azurerm_windows_virtual_machine.sql.id

  source {
    script = sensitive(local.sql_deploy_script) # payload too long to read in a plan; BuildRef shows app changes
  }
  parameter {
    name  = "SqlUser"
    value = local.sql_login
  }
  parameter {
    name  = "WebSubnet"
    value = var.web_subnet_prefix
  }
  protected_parameter {
    name  = "SqlPasswordB64"
    value = base64encode(random_password.sql_login.result)
  }

  timeouts {
    create = "30m"
    update = "30m"
  }

  tags = merge(local.tags, {
    component = local.component.data_store
    }, {
    # Added by hand: Yor 0.1.x does not know this resource type.
    yor_trace = "50715d37-aad7-44fc-be6f-5e88db3b2cd0"
  })

  depends_on = [azurerm_mssql_virtual_machine.sql]
  # A tags-only update makes Azure run the script again (seen 2026-12-24: the
  # rev 1.3 retag re-ran the DB seed, which hung past the 30m timeout). Tags
  # are set on create; script, app and seed changes still re-run it.
  lifecycle {
    ignore_changes = [tags]
  }
}

resource "azurerm_virtual_machine_run_command" "web_app" {
  name               = "deploy-asset-tracker-web"
  location           = azurerm_resource_group.this.location
  virtual_machine_id = azurerm_windows_virtual_machine.web.id

  source {
    script = sensitive(local.web_deploy_script)
  }
  parameter {
    name  = "SqlServer"
    value = azurerm_network_interface.sql.private_ip_address
  }
  parameter {
    name  = "SqlUser"
    value = local.sql_login
  }
  parameter {
    name  = "Posture"
    value = var.enable_cspm_misconfigs ? "legacy" : "hardened"
  }
  parameter {
    name  = "BuildRef"
    value = local.app_build_ref
  }
  protected_parameter {
    name  = "SqlPasswordB64"
    value = base64encode(random_password.sql_login.result)
  }

  timeouts {
    create = "30m"
    update = "30m"
  }

  tags = merge(local.tags, {
    component = local.component.compute
    }, {
    # Added by hand: Yor 0.1.x does not know this resource type.
    yor_trace = "b193e653-c4f0-472a-b3e8-0854d32ea25f"
  })

  depends_on = [azurerm_virtual_machine_run_command.sql_seed, azurerm_virtual_machine_extension.web_iis]
  # A tags-only update makes Azure run the script again (seen 2026-12-24: the
  # rev 1.3 retag re-ran the DB seed, which hung past the 30m timeout). Tags
  # are set on create; script, app and seed changes still re-run it.
  lifecycle {
    ignore_changes = [tags]
  }
}
