locals {
  name = "phx-${var.environment}-${var.suffix}"
  tags = {
    project     = "phoenix"
    environment = var.environment
    managed_by  = "terraform"
    owner       = var.owner_tag
  }
  hub_subnets = {
    AzureFirewallSubnet = { cidr = "10.20.1.0/24" }
    GatewaySubnet       = { cidr = "10.20.2.0/24" }
    resolver-inbound    = { cidr = "10.20.3.0/24", delegation = "Microsoft.Network/dnsResolvers" }
    resolver-outbound   = { cidr = "10.20.4.0/24", delegation = "Microsoft.Network/dnsResolvers" }
    management          = { cidr = "10.20.5.0/24" }
  }
  spokes = {
    prod = {
      aggregate = "10.30.0.0/16"
      workload  = "10.30.10.0/24"
      sources   = ["10.10.10.0/24", "10.60.10.0/24", "10.50.10.10/32"]
      ports     = ["8080"]
    }
    dev = {
      aggregate = "10.40.0.0/16"
      workload  = "10.40.10.0/24"
      sources   = ["10.10.30.0/24"]
      ports     = ["8080"]
    }
    shared = {
      aggregate = "10.50.0.0/16"
      workload  = "10.50.10.0/24"
      sources   = ["10.80.10.0/24"]
      ports     = ["9090"]
    }
  }
  vnet_ids    = merge({ hub = module.hub.id }, { for key, net in module.spokes : key => net.id })
  hq_prefixes = ["10.10.10.0/24", "10.10.20.0/24", "10.10.30.0/24", "10.60.10.0/24", "10.80.10.0/24"]
}

resource "terraform_data" "approval_inputs" {
  lifecycle {
    precondition {
      condition = !var.enable_metered_services || (
        length(var.office_peers) == 2 && length(setsubtract(toset(keys(var.office_peers)), toset(nonsensitive(keys(var.office_psks))))) == 0
      )
      error_message = "Metered services require two explicitly configured HQ peers and a supplied key per peer."
    }
  }
}

module "group" {
  source   = "./modules/resource-group"
  name     = "${local.name}-rg"
  location = var.location
  tags     = local.tags
}

module "hub" {
  source              = "./modules/virtual-network"
  name                = "${local.name}-hub"
  location            = var.location
  resource_group_name = module.group.name
  tags                = local.tags
  address_space       = ["10.20.0.0/16"]
  subnets             = local.hub_subnets
}

module "spokes" {
  for_each            = local.spokes
  source              = "./modules/virtual-network"
  name                = "${local.name}-${each.key}"
  location            = var.location
  resource_group_name = module.group.name
  tags                = local.tags
  address_space       = [each.value.aggregate]
  subnets             = merge({ workload = { cidr = each.value.workload } }, each.key == "shared" ? { private-endpoints = { cidr = "10.50.20.0/24" } } : {})
}

module "peerings" {
  for_each            = module.spokes
  source              = "./modules/peering"
  resource_group_name = module.group.name
  hub                 = { id = module.hub.id, name = module.hub.name }
  spoke               = { id = each.value.id, name = each.value.name }
  gateway_transit     = var.enable_metered_services
  depends_on          = [module.vpn]
}

module "nsgs" {
  for_each            = local.spokes
  source              = "./modules/nsg"
  name                = "${local.name}-${each.key}-nsg"
  location            = var.location
  resource_group_name = module.group.name
  tags                = local.tags
  subnet_id           = module.spokes[each.key].subnet_ids["workload"]
  allowed_sources     = each.value.sources
  ports               = each.value.ports
}

module "vpn" {
  count               = var.enable_metered_services ? 1 : 0
  source              = "./modules/vpn-gateway"
  name                = "${local.name}-vpngw"
  location            = var.location
  resource_group_name = module.group.name
  tags                = local.tags
  subnet_id           = module.hub.subnet_ids["GatewaySubnet"]
  asn                 = 65515
}

module "vpn_peers" {
  for_each                   = var.enable_metered_services ? var.office_peers : {}
  source                     = "./modules/local-network-gateway"
  name                       = "${local.name}-hq-${each.key}"
  location                   = var.location
  resource_group_name        = module.group.name
  tags                       = local.tags
  virtual_network_gateway_id = module.vpn[0].id
  gateway_address            = each.value.public_ip
  bgp_peering_address        = each.value.bgp_ip
  asn                        = each.value.asn
  address_space              = local.hq_prefixes
  shared_key                 = lookup(var.office_psks, each.key, null)
}

module "firewall" {
  count               = var.enable_metered_services ? 1 : 0
  source              = "./modules/firewall"
  name                = "${local.name}-fw"
  location            = var.location
  resource_group_name = module.group.name
  tags                = local.tags
  subnet_id           = module.hub.subnet_ids["AzureFirewallSubnet"]
}

module "routes" {
  for_each            = var.enable_metered_services ? module.spokes : {}
  source              = "./modules/udr"
  name                = "${local.name}-${each.key}-udr"
  location            = var.location
  resource_group_name = module.group.name
  tags                = local.tags
  subnet_id           = each.value.subnet_ids["workload"]
  firewall_ip         = module.firewall[0].private_ip
}

module "private_dns" {
  for_each            = toset(["prod.cloud.test", "shared.test", "privatelink.blob.core.windows.net"])
  source              = "./modules/private-dns"
  name                = each.key
  resource_group_name = module.group.name
  vnet_ids            = local.vnet_ids
  tags                = local.tags
}

module "private_endpoint" {
  count               = var.enable_metered_services ? 1 : 0
  source              = "./modules/private-endpoint"
  name                = "${local.name}-blob-pe"
  location            = var.location
  resource_group_name = module.group.name
  tags                = local.tags
  subnet_id           = module.spokes["shared"].subnet_ids["private-endpoints"]
  private_dns_zone_id = module.private_dns["privatelink.blob.core.windows.net"].id
  storage_name        = "phx${var.environment}${var.suffix}blob"
}

module "resolver" {
  count               = var.enable_metered_services ? 1 : 0
  source              = "./modules/dns-resolver"
  name                = "${local.name}-resolver"
  location            = var.location
  resource_group_name = module.group.name
  tags                = local.tags
  vnet_id             = module.hub.id
  inbound_subnet_id   = module.hub.subnet_ids["resolver-inbound"]
  outbound_subnet_id  = module.hub.subnet_ids["resolver-outbound"]
  inbound_ip          = "10.20.3.4"
  forward_to          = "10.10.20.53"
  spoke_vnet_ids      = { for key, net in module.spokes : key => net.id }
}

module "monitor" {
  count               = var.enable_metered_services ? 1 : 0
  source              = "./modules/monitoring"
  name                = "${local.name}-logs"
  location            = var.location
  resource_group_name = module.group.name
  tags                = local.tags
  diagnostic_targets  = { firewall = module.firewall[0].id }
}

output "resource_group_name" { value = module.group.name }
output "vnet_ids" { value = local.vnet_ids }
output "vpn_peer_names" { value = sort(keys(module.vpn_peers)) }
output "resolver_inbound_ip" { value = try(module.resolver[0].inbound_ip, null) }
output "metered_services_enabled" { value = var.enable_metered_services }
