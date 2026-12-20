terraform {
  required_providers {
    azurerm = { source = "hashicorp/azurerm" }
  }
}

variable "name" { type = string }

variable "location" { type = string }

variable "resource_group_name" { type = string }

variable "tags" { type = map(string) }

variable "virtual_network_gateway_id" { type = string }

variable "gateway_address" { type = string }

variable "bgp_peering_address" { type = string }

variable "asn" { type = number }

variable "address_space" { type = list(string) }

variable "shared_key" {
  type      = string
  sensitive = true
}

resource "azurerm_local_network_gateway" "this" {
  name                = var.name
  location            = var.location
  resource_group_name = var.resource_group_name
  gateway_address     = var.gateway_address
  address_space       = var.address_space
  tags                = var.tags
  bgp_settings {
    asn                 = var.asn
    bgp_peering_address = var.bgp_peering_address
  }
}
resource "azurerm_virtual_network_gateway_connection" "this" {
  name                       = "${var.name}-ipsec"
  location                   = var.location
  resource_group_name        = var.resource_group_name
  type                       = "IPsec"
  virtual_network_gateway_id = var.virtual_network_gateway_id
  local_network_gateway_id   = azurerm_local_network_gateway.this.id
  enable_bgp                 = true
  shared_key                 = var.shared_key
  tags                       = var.tags
}

output "id" { value = azurerm_local_network_gateway.this.id }

output "connection_id" { value = azurerm_virtual_network_gateway_connection.this.id }
