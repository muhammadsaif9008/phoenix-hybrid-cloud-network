# IP Addressing Plan

[Design constants](../lab/topology/design-constants.yaml) are canonical. Names below are Docker Compose services; containers follow `phoenix-<service>-1`.

| Zone | Aggregate | Allocations |
|---|---|---|
| Budapest HQ (hq1, hq2) | 10.10.0.0/16 | VLAN 10 employees 10.10.10.0/24; VLAN 20 services 10.10.20.0/24 (hqdns 10.10.20.53); VLAN 30 developers 10.10.30.0/24; VLAN 40 guests 10.10.40.0/24 |
| Azure hub (azhub locally) | 10.20.0.0/16 | Firewall 10.20.1.0/24; gateway 10.20.2.0/24; resolver inbound 10.20.3.0/24 (10.20.3.4), outbound 10.20.4.0/24; management 10.20.5.0/24 |
| Production | 10.30.0.0/16 | 10.30.10.0/24: prod .10, database .11 |
| Development | 10.40.0.0/16 | 10.40.10.0/24: dev .10 |
| Shared | 10.50.0.0/16 | 10.50.10.0/24: shared .10 |
| Frankfurt (fra) | 10.60.0.0/16 | 10.60.10.0/24: gateway .2, branch .10 |
| London | 10.70.0.0/16 | Reserved, no tunnel assigned |
| Management | 10.80.0.0/16 | HQ VLAN 80 10.80.10.0/24; tooling 10.80.250.0/24 |

| Transit (10.250.0.0/16) | Allocation | Endpoints |
|---|---|---|
| Primary IPsec (XFRM 101) | 10.250.0.0/30 | hq1 .1, azhub .2 |
| Backup IPsec (XFRM 102) | 10.250.0.4/30 | hq2 .5, azhub .6 |
| HQ OSPF VLAN 250 | 10.250.1.0/30 | hq1 .1, hq2 .2 |
| Frankfurt primary eBGP | 10.250.1.4/30 | hq1 .5, fra .6 |
| Frankfurt backup eBGP | 10.250.1.8/30 | hq2 .9, fra .10 |
| HQ loopbacks | 10.250.2.1/32 and 10.250.2.2/32 | hq1 and hq2 |
| Underlay | 10.250.250.0/24 | hq1 .11, hq2 .12, azhub .13, fra .14 |
| Trunk bridge | 10.250.249.0/24 | Lab-only |
| Outside | 10.250.248.0/24 | azhub .2, public .10 |

HQ gateways are .1 virtual, .2 hq1, and .3 hq2 per VLAN; client services employee, developer, guest and manager use .10 in their VLANs. A /24 provides 254 ordinary usable addresses or 251 on Azure; a /30 provides two usable addresses. Do not advertise transit as workload reachability. Get any real Azure BGP addresses from Azure rather than reusing these /30s. Run `make address-check` with relevant VPNs connected; compare host, guest and Docker routes before starting.
