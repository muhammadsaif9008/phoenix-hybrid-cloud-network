mock_provider "azurerm" {}

variables {
  environment = "dev"
  suffix      = "mock01"
}

run "baseline_network" {
  command = plan

  assert {
    condition     = length(output.vnet_ids) == 4 && length(module.peerings) == 3
    error_message = "Expected one hub, three spokes and reciprocal spoke peerings."
  }
  assert {
    condition     = length(module.nsgs) == 3 && length(module.private_dns) == 3
    error_message = "Expected three workload security policies and three private zones."
  }
  assert {
    condition     = !output.metered_services_enabled && length(module.routes) == 0 && length(module.vpn) == 0
    error_message = "The default must not enable optional metered services."
  }
}

run "metered_services_fixture" {
  command = plan

  variables {
    environment             = "prod"
    enable_metered_services = true
    office_peers = {
      primary   = { public_ip = "192.0.2.11", bgp_ip = "10.250.0.1", asn = 65010 }
      secondary = { public_ip = "192.0.2.12", bgp_ip = "10.250.0.5", asn = 65010 }
    }
    office_psks = { primary = "MOCK-NOT-A-CREDENTIAL-1", secondary = "MOCK-NOT-A-CREDENTIAL-2" }
  }

  assert {
    condition     = output.resolver_inbound_ip == "10.20.3.4" && length(output.vpn_peer_names) == 2
    error_message = "The resolver and redundant office peers must match the addressing plan."
  }
  assert {
    condition     = length(module.firewall) == 1 && length(module.routes) == 3 && length(module.private_endpoint) == 1 && length(module.monitor) == 1
    error_message = "Expected central firewall, three UDRs, a private endpoint and diagnostics."
  }
}

run "reject_missing_vpn_peers" {
  command = plan

  variables {
    environment             = "shared"
    enable_metered_services = true
  }

  expect_failures = [terraform_data.approval_inputs]
}
