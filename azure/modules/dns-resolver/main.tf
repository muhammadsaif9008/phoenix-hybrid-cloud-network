terraform {
  required_providers {
    azurerm = { source = "hashicorp/azurerm" }
  }
}

variable "name" { type = string }

variable "location" { type = string }

variable "resource_group_name" { type = string }

variable "tags" { type = map(string) }

variable "vnet_id" { type = string }

variable "inbound_subnet_id" { type = string }

variable "outbound_subnet_id" { type = string }

variable "inbound_ip" { type = string }

variable "forward_to" { type = string }

variable "spoke_vnet_ids" { type = map(string) }

resource "azurerm_private_dns_resolver" "this" {
  name                = var.name
  location            = var.location
  resource_group_name = var.resource_group_name
  virtual_network_id  = var.vnet_id
  tags                = var.tags
}
resource "azurerm_private_dns_resolver_inbound_endpoint" "this" {
  name                    = "${var.name}-in"
  location                = var.location
  private_dns_resolver_id = azurerm_private_dns_resolver.this.id
  ip_configurations {
    private_ip_allocation_method = "Static"
    private_ip_address           = var.inbound_ip
    subnet_id                    = var.inbound_subnet_id
  }
  tags = var.tags
}
resource "azurerm_private_dns_resolver_outbound_endpoint" "this" {
  name                    = "${var.name}-out"
  location                = var.location
  private_dns_resolver_id = azurerm_private_dns_resolver.this.id
  subnet_id               = var.outbound_subnet_id
  tags                    = var.tags
}
resource "azurerm_private_dns_resolver_dns_forwarding_ruleset" "this" {
  name                                       = "${var.name}-forwarding"
  location                                   = var.location
  resource_group_name                        = var.resource_group_name
  private_dns_resolver_outbound_endpoint_ids = [azurerm_private_dns_resolver_outbound_endpoint.this.id]
  tags                                       = var.tags
}
resource "azurerm_private_dns_resolver_forwarding_rule" "office" {
  name                      = "OfficeTest"
  dns_forwarding_ruleset_id = azurerm_private_dns_resolver_dns_forwarding_ruleset.this.id
  domain_name               = "office.test."
  enabled                   = true
  target_dns_servers {
    ip_address = var.forward_to
    port       = 53
  }
}
resource "azurerm_private_dns_resolver_virtual_network_link" "this" {
  for_each                  = var.spoke_vnet_ids
  name                      = each.key
  dns_forwarding_ruleset_id = azurerm_private_dns_resolver_dns_forwarding_ruleset.this.id
  virtual_network_id        = each.value
}

output "id" { value = azurerm_private_dns_resolver.this.id }

output "inbound_ip" { value = var.inbound_ip }
