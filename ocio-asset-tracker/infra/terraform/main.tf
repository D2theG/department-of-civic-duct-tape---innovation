# -----------------------------------------------------------------------------
# Resource group & network (DCDTI-STD-001 §7.2)
# -----------------------------------------------------------------------------

resource "azurerm_resource_group" "this" {
  name     = local.names.rg
  location = var.location
  tags = merge(local.tags, { component = local.component.platform }, {
    yor_trace = "f491cf93-df7e-4270-acc2-5d24a8cd60d4"
  })
}

resource "azurerm_virtual_network" "this" {
  name                = local.names.vnet
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  address_space       = [var.vnet_address_space]
  tags = merge(local.tags, { component = local.component.platform }, {
    yor_trace = "596497a2-4beb-4d3f-8db4-aa83684fb3fa"
  })
}

resource "azurerm_subnet" "web" {
  name                 = local.names.snet_web
  resource_group_name  = azurerm_resource_group.this.name
  virtual_network_name = azurerm_virtual_network.this.name
  address_prefixes     = [var.web_subnet_prefix]
}

resource "azurerm_subnet" "data" {
  name                 = local.names.snet_dat
  resource_group_name  = azurerm_resource_group.this.name
  virtual_network_name = azurerm_virtual_network.this.name
  address_prefixes     = [var.data_subnet_prefix]
  # The SQL VM has no public IP. New subnets are private by default, so allow
  # Azure's default outbound access for Windows Update and agent downloads
  # (a NAT gateway is the production answer; it costs more than this lab needs).
  default_outbound_access_enabled = true
}

# --- Web tier NSG ---------------------------------------------------------------

resource "azurerm_network_security_group" "web" {
  name                = local.names.nsg_web
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  tags = merge(local.tags, { component = local.component.platform }, {
    yor_trace = "8db5bfd9-67a4-47fd-a5c2-a1b37137f1d5"
  })
}

resource "azurerm_network_security_rule" "web_http" {
  count = length(var.operator_source_ranges) > 0 ? 1 : 0

  name                        = "allow-http-operator"
  priority                    = 100
  direction                   = "Inbound"
  access                      = "Allow"
  protocol                    = "Tcp"
  source_port_range           = "*"
  destination_port_range      = "80"
  source_address_prefixes     = var.operator_source_ranges
  destination_address_prefix  = var.web_subnet_prefix
  resource_group_name         = azurerm_resource_group.this.name
  network_security_group_name = azurerm_network_security_group.web.name
}

# Legacy posture: RDP straight to the web VM (CSPM finding, DCDTI-STD-001 §7.3).
resource "azurerm_network_security_rule" "web_rdp" {
  count = var.enable_cspm_misconfigs && length(var.operator_source_ranges) > 0 ? 1 : 0

  name                        = "allow-rdp-operator"
  priority                    = 110
  direction                   = "Inbound"
  access                      = "Allow"
  protocol                    = "Tcp"
  source_port_range           = "*"
  destination_port_range      = "3389"
  source_address_prefixes     = var.operator_source_ranges
  destination_address_prefix  = var.web_subnet_prefix
  resource_group_name         = azurerm_resource_group.this.name
  network_security_group_name = azurerm_network_security_group.web.name
}

resource "azurerm_subnet_network_security_group_association" "web" {
  subnet_id                 = azurerm_subnet.web.id
  network_security_group_id = azurerm_network_security_group.web.id
}

# --- Data tier NSG: SQL from the web subnet only ----------------------------------

resource "azurerm_network_security_group" "data" {
  name                = local.names.nsg_data
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  tags = merge(local.tags, { component = local.component.platform }, {
    yor_trace = "fdec5d0b-9035-4f4d-8a5f-b103d7c3218d"
  })
}

resource "azurerm_network_security_rule" "data_sql_from_web" {
  name                        = "allow-sql-from-web"
  priority                    = 100
  direction                   = "Inbound"
  access                      = "Allow"
  protocol                    = "Tcp"
  source_port_range           = "*"
  destination_port_range      = "1433"
  source_address_prefix       = var.web_subnet_prefix
  destination_address_prefix  = var.data_subnet_prefix
  resource_group_name         = azurerm_resource_group.this.name
  network_security_group_name = azurerm_network_security_group.data.name
}

# The default AllowVnetInBound rule would let the web VM reach every port on
# the SQL VM; this closes everything else from inside the VNet.
resource "azurerm_network_security_rule" "data_deny_vnet" {
  name                        = "deny-other-vnet-inbound"
  priority                    = 4000
  direction                   = "Inbound"
  access                      = "Deny"
  protocol                    = "*"
  source_port_range           = "*"
  destination_port_range      = "*"
  source_address_prefix       = "VirtualNetwork"
  destination_address_prefix  = "*"
  resource_group_name         = azurerm_resource_group.this.name
  network_security_group_name = azurerm_network_security_group.data.name
}

resource "azurerm_subnet_network_security_group_association" "data" {
  subnet_id                 = azurerm_subnet.data.id
  network_security_group_id = azurerm_network_security_group.data.id
}

# -----------------------------------------------------------------------------
# Azure Policy: audit (not deny) the Core Five tags on everything in the RG.
# -----------------------------------------------------------------------------

data "azurerm_policy_definition" "require_tag" {
  display_name = "Require a tag on resources"
}

resource "azurerm_resource_group_policy_assignment" "audit_tag" {
  for_each = toset(module.taxonomy.core_five_keys)

  name                 = "audit-tag-${each.key}"
  display_name         = "DCDTI audit: required tag '${each.key}'"
  resource_group_id    = azurerm_resource_group.this.id
  policy_definition_id = data.azurerm_policy_definition.require_tag.id
  enforce              = false

  parameters = jsonencode({
    tagName = { value = each.key }
  })

  non_compliance_message {
    content = "DCDTI-STD-001 §2.1: every resource must carry the '${each.key}' tag."
  }
}
