# -----------------------------------------------------------------------------
# Credentials: generated, kept only in Terraform state (GitLab-managed in CI).
# The characters are limited to ones that are safe in a SQL connection string
# and in PowerShell, because the legacy app keeps one in web.config.
# -----------------------------------------------------------------------------

resource "random_password" "admin" {
  length           = 24
  min_upper        = 2
  min_lower        = 2
  min_numeric      = 2
  min_special      = 2
  override_special = "!#%*-_=+"
}

resource "random_password" "sql_login" {
  length           = 24
  min_upper        = 2
  min_lower        = 2
  min_numeric      = 2
  min_special      = 2
  override_special = "!#%*-_=+"
}

locals {
  # Legacy posture: patching off. Hardened: platform-orchestrated on the web VM
  # (Azure Edition supports it), OS-managed on the SQL Server image.
  web_patch_mode = var.enable_cspm_misconfigs ? "Manual" : "AutomaticByPlatform"
  sql_patch_mode = var.enable_cspm_misconfigs ? "Manual" : "AutomaticByOS"
}

# -----------------------------------------------------------------------------
# Web VM: IIS + .NET Framework 4.8 (DCDTI-STD-001 §7.2)
# -----------------------------------------------------------------------------

resource "azurerm_public_ip" "web" {
  name                = local.names.pip_web
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  allocation_method   = "Static"
  sku                 = "Standard"
  tags = merge(local.tags, { component = local.component.platform }, {
    yor_trace = "b68ea908-05a1-40d0-931b-bdd51415a0ec"
  })
}

resource "azurerm_network_interface" "web" {
  name                = "nic-${local.names.vm_web}"
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  tags = merge(local.tags, { component = local.component.compute }, {
    yor_trace = "8642ec83-9220-4147-8e65-4b41f7d2cc27"
  })

  ip_configuration {
    name                          = "primary"
    subnet_id                     = azurerm_subnet.web.id
    private_ip_address_allocation = "Dynamic"
    public_ip_address_id          = azurerm_public_ip.web.id
  }
}

resource "azurerm_windows_virtual_machine" "web" {
  name                  = local.names.vm_web
  computer_name         = local.computer_names.web
  location              = azurerm_resource_group.this.location
  resource_group_name   = azurerm_resource_group.this.name
  size                  = var.web_vm_size
  admin_username        = var.admin_username
  admin_password        = random_password.admin.result
  network_interface_ids = [azurerm_network_interface.web.id]

  secure_boot_enabled        = true
  vtpm_enabled               = true
  encryption_at_host_enabled = var.encryption_at_host

  patch_mode                = local.web_patch_mode
  automatic_updates_enabled = !var.enable_cspm_misconfigs
  reboot_setting            = local.web_patch_mode == "AutomaticByPlatform" ? "IfRequired" : null

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.web_vm.id]
  }

  os_disk {
    name                 = "osdisk-${local.names.vm_web}"
    caching              = "ReadWrite"
    storage_account_type = "Premium_LRS"
  }

  source_image_reference {
    publisher = var.web_image.publisher
    offer     = var.web_image.offer
    sku       = var.web_image.sku
    version   = var.web_image.version
  }

  # Managed boot diagnostics (no storage account).
  boot_diagnostics {}

  tags = merge(local.tags, { component = local.component.compute }, {
    yor_trace = "ad26406d-daf8-4273-95e7-0cf8f2feb266"
  })
}

# IIS with ASP.NET 4.8. The application itself is built and published later
# by scripts/deploy-web.ps1 through Azure Run Command (DCDTI-STD-001 §7.1).
resource "azurerm_virtual_machine_extension" "web_iis" {
  name                       = "install-iis"
  virtual_machine_id         = azurerm_windows_virtual_machine.web.id
  publisher                  = "Microsoft.Compute"
  type                       = "CustomScriptExtension"
  type_handler_version       = "1.10"
  auto_upgrade_minor_version = true

  settings = jsonencode({
    commandToExecute = "powershell -NoProfile -ExecutionPolicy Bypass -Command \"Install-WindowsFeature -Name Web-Server,Web-Asp-Net45,NET-Framework-45-ASPNET -IncludeManagementTools\""
  })

  tags = merge(local.tags, { component = local.component.compute }, {
    yor_trace = "860423f5-c279-4cf1-bd6e-c0ca8bb8e488"
  })
}

# -----------------------------------------------------------------------------
# SQL VM: SQL Server 2022 Developer, private only (DCDTI-STD-001 §7.2)
# -----------------------------------------------------------------------------

resource "azurerm_network_interface" "sql" {
  name                = "nic-${local.names.vm_sql}"
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  tags = merge(local.tags, { component = local.component.data_store }, {
    yor_trace = "cf396af5-60f7-47a0-9ea0-38f33dcc0bfe"
  })

  ip_configuration {
    name                          = "primary"
    subnet_id                     = azurerm_subnet.data.id
    private_ip_address_allocation = "Dynamic"
  }
}

resource "azurerm_windows_virtual_machine" "sql" {
  name                  = local.names.vm_sql
  computer_name         = local.computer_names.sql
  location              = azurerm_resource_group.this.location
  resource_group_name   = azurerm_resource_group.this.name
  size                  = var.sql_vm_size
  admin_username        = var.admin_username
  admin_password        = random_password.admin.result
  network_interface_ids = [azurerm_network_interface.sql.id]

  secure_boot_enabled        = true
  vtpm_enabled               = true
  encryption_at_host_enabled = var.encryption_at_host

  patch_mode                = local.sql_patch_mode
  automatic_updates_enabled = !var.enable_cspm_misconfigs

  os_disk {
    name                 = "osdisk-${local.names.vm_sql}"
    caching              = "ReadWrite"
    storage_account_type = "Premium_LRS"
  }

  source_image_reference {
    publisher = var.sql_image.publisher
    offer     = var.sql_image.offer
    sku       = var.sql_image.sku
    version   = var.sql_image.version
  }

  boot_diagnostics {}

  tags = merge(local.tags, { component = local.component.data_store, data_class = "internal" }, {
    yor_trace = "7cfb149e-237a-40b9-b58b-4cb404a93433"
  })
}

# Registers the VM with the SQL IaaS Agent: private connectivity on 1433 and
# mixed-mode authentication with one SQL login, which the legacy app uses from
# a plaintext web.config (DCDTI-STD-001 §7.3).
resource "azurerm_mssql_virtual_machine" "sql" {
  virtual_machine_id               = azurerm_windows_virtual_machine.sql.id
  sql_license_type                 = "PAYG"
  sql_connectivity_type            = "PRIVATE"
  sql_connectivity_port            = 1433
  sql_connectivity_update_username = local.sql_login
  sql_connectivity_update_password = random_password.sql_login.result

  tags = merge(local.tags, { component = local.component.data_store, data_class = "internal" }, {
    yor_trace = "cd2decf7-d71a-4f9c-adcb-15f940ec71d3"
  })
}
