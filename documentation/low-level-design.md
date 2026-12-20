# Low-Level Design

See the [canonical LLD diagrams](../architecture/low-level-design/README.md), [IP allocations](ip-addressing-plan.md), [routing policy](routing-design.md) and [DNS ownership](dns-design.md). The [canonical constants](../lab/topology/design-constants.yaml) document the hq1, hq2, azhub and fra services (containers use phoenix-<service>-1). Managed Azure behavior is not inferred from the lab.

| Plane | Contract | Verification |
|---|---|---|
| LAN | 802.1Q departmental links, virtual default gateways at HQ, OSPF within HQ | Host MAC/gateway and route visible; no guest connectivity to internal services |
| WAN | Underlay IP connectivity isolated from payload; route-based IPsec with unique transit /30s and eBGP | Expected tunnel SAs and prefix allowlists; each path independently reachable |
| Azure | Hub gateway transit; directional peerings; NSGs plus optional Firewall/UDRs; workload resources private | Inspect effective routes and NSGs at workloads, then test both traffic directions |
| DNS | Conditional forwarding by suffix with separate authorities | Query correct record from each side; test negative answers and fault window |
| Observability | Export router, tunnel, host and application signals to local Prometheus; Grafana queries local data | Compare alert times to probe events; export redacted evidence |
| Recovery | Approval for state-changing actions; allowlist, cooldown, bounded retries, rollback and stop | A failed action escalates without loops; routing failover has no automation dependency |

**Naming:** use `phx-<env>-<region>-<role>-<nn>` where service naming rules permit, resource groups per deployment lifetime, and tags for project, environment, owner alias, expiry and cost centre. Retain deployment identifiers privately when correlating evidence. Pin guest and image versions only after native compatibility verification.
