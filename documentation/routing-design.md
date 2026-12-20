# Routing Design

| Service | ASN | Peerings |
|---|---:|---|
| hq1 / hq2 | 65010 | iBGP via loopbacks; eBGP to azhub over separate IPsec paths and to fra over branch links |
| azhub / Azure VPN Gateway | 65515 | Local BGP over XFRM 101/102; managed gateway design remains unverified |
| fra | 65060 | Dual-homed eBGP to hq1/hq2 (10.250.1.4/30 and 10.250.1.8/30), not direct to azhub |
| London | 65070 | Reserved; no session |

HQ routers form an OSPF area 0 adjacency on VLAN 250 (10.250.1.0/30). Keep transport independent of the IPsec overlay. Filters admit intended routes and omit guests and transit; routes learned from Azure over iBGP are not announced back to Azure. Local preference selects hq1/primary in both directions. Check return FIB independently; Azure policy and peering effects require live validation.

A tunnel fault needn't move the VRRP gateway: hq1 can forward through hq2 while reply traffic reaches the client via hq2. HQ permits explicitly scoped tuples before connection tracking; the hub boundary stays stateful. Router loss, unlike tunnel-only loss, moves the VRRP gateway. See the [local forwarding note](../lab/README.md) and [measured FT series](testing-and-validation-report.md).

For future Azure use validate peering gateway transit, use-remote-gateway settings, propagated routes and inspection UDRs. Peering is non-transitive; confirm allowed flows and reply path independently of the local result.
