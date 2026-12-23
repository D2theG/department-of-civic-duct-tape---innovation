output "resource_group_name" {
  value = azurerm_resource_group.this.name
}

output "web_vm_name" {
  value = azurerm_windows_virtual_machine.web.name
}

output "sql_vm_name" {
  value = azurerm_windows_virtual_machine.sql.name
}

output "web_public_ip" {
  value = azurerm_public_ip.web.ip_address
}

output "web_url" {
  description = "Reachable only from operator_source_ranges."
  value       = "http://${azurerm_public_ip.web.ip_address}"
}

output "sql_private_ip" {
  value = azurerm_network_interface.sql.private_ip_address
}

output "admin_username" {
  value = var.admin_username
}

output "admin_password" {
  description = "Local administrator password for both VMs. `terraform output -raw admin_password`"
  value       = random_password.admin.result
  sensitive   = true
}

output "sql_login" {
  description = "SQL login the app uses (mixed mode)."
  value       = { username = azurerm_mssql_virtual_machine.sql.sql_connectivity_update_username, password = random_password.sql_login.result }
  sensitive   = true
}

output "deploy_status" {
  description = "Result of the last Run Command deploy on each VM (CI fails the apply unless both succeeded)."
  value = {
    for k, rc in {
      sql = azurerm_virtual_machine_run_command.sql_seed
      web = azurerm_virtual_machine_run_command.web_app
      } : k => {
      state     = try(rc.instance_view[0].execution_state, "unknown")
      exit_code = try(rc.instance_view[0].exit_code, -1)
      output    = try(rc.instance_view[0].output, "")
      error     = try(rc.instance_view[0].error_message, "")
    }
  }
}

output "app_build_ref" {
  description = "Content hash of app/ as deployed (shown in the app footer)."
  value       = local.app_build_ref
}
