terraform {
  required_providers {
    azurerm = { source = "hashicorp/azurerm" }
  }
}

variable "resource_group_name" { type = string }

variable "hub" { type = object({ id = string, name = string }) }

variable "spoke" { type = object({ id = string, name = string }) }

variable "gateway_transit" { type = bool }

resource "azurerm_virtual_network_peering" "hub_to_spoke" {
  name                         = "to-${var.spoke.name}"
  resource_group_name          = var.resource_group_name
  virtual_network_name         = var.hub.name
  remote_virtual_network_id    = var.spoke.id
  allow_virtual_network_access = true
  allow_forwarded_traffic      = true
  allow_gateway_transit        = var.gateway_transit
}
resource "azurerm_virtual_network_peering" "spoke_to_hub" {
  name                         = "to-${var.hub.name}"
  resource_group_name          = var.resource_group_name
  virtual_network_name         = var.spoke.name
  remote_virtual_network_id    = var.hub.id
  allow_virtual_network_access = true
  allow_forwarded_traffic      = true
  use_remote_gateways          = var.gateway_transit
}

output "hub_to_spoke" { value = azurerm_virtual_network_peering.hub_to_spoke.id }

output "spoke_to_hub" { value = azurerm_virtual_network_peering.spoke_to_hub.id }
