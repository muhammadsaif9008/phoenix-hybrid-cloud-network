terraform {
  required_providers {
    azurerm = { source = "hashicorp/azurerm" }
  }
}

variable "name" { type = string }

variable "location" { type = string }

variable "resource_group_name" { type = string }

variable "tags" { type = map(string) }

variable "subnet_id" { type = string }

variable "asn" { type = number }

resource "azurerm_public_ip" "this" {
  for_each            = toset(["primary", "secondary"])
  name                = "${var.name}-${each.key}-pip"
  location            = var.location
  resource_group_name = var.resource_group_name
  allocation_method   = "Static"
  sku                 = "Standard"
  tags                = var.tags
}
resource "azurerm_virtual_network_gateway" "this" {
  name                = var.name
  location            = var.location
  resource_group_name = var.resource_group_name
  type                = "Vpn"
  vpn_type            = "RouteBased"
  active_active       = true
  enable_bgp          = true
  sku                 = "VpnGw2AZ"
  tags                = var.tags
  bgp_settings {
    asn = var.asn
  }
  dynamic "ip_configuration" {
    for_each = azurerm_public_ip.this
    content {
      name                          = ip_configuration.key
      public_ip_address_id          = ip_configuration.value.id
      private_ip_address_allocation = "Dynamic"
      subnet_id                     = var.subnet_id
    }
  }
}

output "id" { value = azurerm_virtual_network_gateway.this.id }
