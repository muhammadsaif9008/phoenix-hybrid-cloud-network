# DNS Design

| Query | Authority | Conditional path |
|---|---|---|
| app.prod.cloud.test | Production private zone | HQ 10.10.20.53 forwards `prod.cloud.test` to Azure inbound 10.20.3.4 |
| files.office.test | HQ authoritative service | Cloud resolver outbound ruleset sends `office.test` to 10.10.20.53 |
| monitoring.shared.test | Shared private zone | HQ forwards `shared.test` to inbound; Azure-linked clients use private zone |

The hqdns and azdns CoreDNS services locally emulate the Azure inbound service and outbound forwarding contract, not the managed implementation itself. Link Azure private zones and the outbound ruleset to the correct originating VNets; if using an Azure private endpoint, follow service-specific private-zone naming and use the fictional application record as a documented alias only when supported. Do not point an Azure inbound endpoint or DNS suffix back to itself.

Allow UDP and TCP 53 only between designated clients/resolvers and peer forwarding endpoints. Require both route and firewall reachability and avoid dual authority for the same zone. Keep separate authoritative vs forwarding zones; do not forward all failures to the other side. During a fault, compare a direct authority query and normal client resolution, positive/negative caches and TCP fallback; restore the service before changing zone links. Preserve actual answers, resolver used and timing in FT-03 evidence. See [troubleshooting](troubleshooting/README.md).
