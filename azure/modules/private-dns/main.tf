terraform {
  required_providers {
    azurerm = { source = "hashicorp/azurerm" }
  }
}

variable "name" { type = string }

variable "resource_group_name" { type = string }

variable "vnet_ids" { type = map(string) }

variable "tags" { type = map(string) }

resource "azurerm_private_dns_zone" "this" {
  name                = var.name
  resource_group_name = var.resource_group_name
  tags                = var.tags
}
resource "azurerm_private_dns_zone_virtual_network_link" "this" {
  for_each              = var.vnet_ids
  name                  = "${replace(var.name, ".", "-")}-${each.key}"
  resource_group_name   = var.resource_group_name
  private_dns_zone_name = azurerm_private_dns_zone.this.name
  virtual_network_id    = each.value
  registration_enabled  = false
  tags                  = var.tags
}

output "id" { value = azurerm_private_dns_zone.this.id }
