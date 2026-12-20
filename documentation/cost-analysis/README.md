# Cost Analysis

Target **€0 recurring cloud expenditure**. The lab uses existing hardware and open/free tools (verify terms); power and optional storage are real personal costs, not recurring cloud charges. The static site has no paid backend. GitHub Pages eligibility and limits depend on account and repository visibility. Azure credits are a temporary option, not permanent architecture.

## Temporary Azure estimate — verify at time of deployment

Use these **range endpoints**, not fixed quotes: pick the approved region, currency, SKU, expected traffic and test window. Enter current lower/upper meter rates from the linked sources; no numeric cloud estimate is asserted before these inputs are known.

| Meter | Low scenario | High scenario and source |
|---|---|---|
| Resource groups/VNets/subnets/NSGs/routes | Control-plane baseline only | Add peering flow in both directions, internet egress, public IPs: [VNet](https://azure.microsoft.com/pricing/details/virtual-network/), [bandwidth](https://azure.microsoft.com/pricing/details/bandwidth/), [IP](https://azure.microsoft.com/pricing/details/ip-addresses/) |
| Private DNS/resolver | DNS zone + queries only if in scope | Zone and query charges plus inbound/outbound endpoint and ruleset charges where applicable: [DNS](https://azure.microsoft.com/pricing/details/dns/), [resolver](https://azure.microsoft.com/pricing/details/dns-private-resolver/) |
| Private endpoints | Omitted when unapproved | Endpoint-hours plus processed data: [Private Link](https://azure.microsoft.com/pricing/details/private-link/) |
| VPN Gateway | Omitted when unapproved | Selected gateway-SKU hours plus applicable transfer/public IP charges: [VPN Gateway](https://azure.microsoft.com/pricing/details/vpn-gateway/) |
| Azure Firewall | Omitted when unapproved | Selected firewall tier hours plus processed GB and related IP/inspection logs: [Firewall](https://azure.microsoft.com/pricing/details/azure-firewall/) |
| Test workloads and monitoring | Local test endpoints/metrics only | VM and disk hours plus log ingestion, retention or storage where used: [Linux VMs](https://azure.microsoft.com/pricing/details/virtual-machines/linux/), [Monitor](https://azure.microsoft.com/pricing/details/monitor/) |

For each case calculate Σ(rate × quantity), including partial-day billing, regional pricing, likely traffic, currency/tax and cleanup margin. Save low/high estimates and approved maximum duration. Check [Pricing Calculator](https://azure.microsoft.com/pricing/calculator/), [Azure for Students](https://azure.microsoft.com/free/students/), current balance, eligible meters and spending protection. Alerts may lag and are not hard caps. Without verified coverage and explicit approval: no apply.

Prioritize resource groups, VNets, subnets, peerings, NSGs and routes before DNS/endpoints; deploy a gateway/firewall only if approved. Capture redacted portal topology/effective routes, apply output, actual connectivity/DNS, monitoring and cost evidence. Destroy resources before expiry, check for retained disks/IPs/private endpoints/log workspaces and dependent resources across resource groups, and verify later billing data after ingestion catches up. Record deletion confirmation and unresolved Azure coverage.
