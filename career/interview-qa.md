# Interview Q&A

## 30 technical questions

### 1. Why hub-and-spoke?

It centralizes shared connectivity without flattening workload trust. Peering is non-transitive, so forwarding is explicitly designed.

### 2. Why is Azure temporary?

Managed VPN, Firewall and other meters can accrue costs. Local reproduction and static Pages are independent of cloud credits.

### 3. What does the lab not prove?

It models logical behavior, not a managed gateway SKU, Azure quotas or physical redundancy.

### 4. Why arm64 Linux on M3?

This Compose lab needs a Linux guest exposing VLAN, macvlan, XFRM, VRRP, nftables and netem. Native arm64 avoids default x86 translation overhead, but the M3 runtime is still unverified.

### 5. How would you choose subnet sizes?

Count present and future endpoints plus platform reservations; allocate aligned ranges without overlap.

### 6. What is the purpose of a /30?

Four addresses with two usable endpoints in this local point-to-point plan.

### 7. Why separate underlay and overlay?

The transport must still reach VPN peers if overlay routes are withdrawn.

### 8. What is a VLAN?

An independent Layer 2 broadcast domain; tagged trunks carry multiple VLANs over one link.

### 9. Why a first-hop virtual IP?

Hosts retain one default gateway while redundant routers assume ownership; OSPF alone does not move a host gateway.

### 10. What does OSPF do at HQ?

It computes internal routes from link-state information. Passive VLANs advertise prefixes without forming user-facing adjacencies.

### 11. Why eBGP on VPN links?

Separate routing domains exchange explicitly authorized reachability and withdraw paths as sessions fail.

### 12. How do local preference and prepending differ?

Local preference controls outgoing selection inside the receiving AS; prepending influences external choices only if their policy permits.

### 13. How do you prevent route leaks?

Allowlist scoped origination and ingress, reject transit/guest/management, and avoid mutual wholesale redistribution.

### 14. What causes asymmetry?

Different exit preference or UDRs can make replies take another path; stateful controls may drop them. Check both FIBs.

### 15. What does route-based IPsec mean here?

Route selection sends eligible traffic toward tunnel interfaces; IPsec protects the transport and BGP advertises reachability.

### 16. How do you tune convergence?

Measure initial timers and stability; shorten only if both peers support it and application probes show a benefit.

### 17. What is gateway transit?

Hub peering permits transit and the spoke elects remote gateways; actual effective routes must confirm it.

### 18. When use an Azure UDR?

For an explicit next hop such as approved centralized inspection. Validate precedence, platform constraints and return path.

### 19. What does a private endpoint provide?

A private IP for a supported service in the VNet; secure DNS and public-network policy are separate tasks.

### 20. How does cloud DNS resolve office.test?

The linked outbound ruleset forwards just office.test to HQ's authority over the approved network path.

### 21. How do you prevent DNS loops?

Each suffix has a single authority; forwarding is conditional and never points a suffix back to the forwarder.

### 22. What distinguishes NSG and Firewall?

NSGs enforce distributed network rules; Firewall can centralize inspection. Neither is proven by a local nftables test.

### 23. How do you validate a deny?

Use a reachable test service with a positive control, then prove the scoped deny through the intended path and counters.

### 24. What does Terraform validate do?

It checks configuration structure with initialized providers; it does not apply, test permissions or prove real networking.

### 25. What do mock tests add?

They exercise input/output and resource assumptions without API calls. Cloud behavior still requires authorized real tests.

### 26. Why protect Terraform state?

State can contain sensitive values and resource metadata; restrict access and never export it with a public backup.

### 27. What role does Prometheus play?

It scrapes time series and evaluates rules; Grafana renders views and Alertmanager routes notifications.

### 28. Why isn't an alert a remediation decision?

An alert proves a rule fired, not a root cause. Verify scope and authorization before any bounded action.

### 29. How are MTTD and MTTR calculated?

Average observed fault-to-detection and fault-to-sustained-restoration separately. FT-01 had five trials: 2.995 s MTTD and 4.184 s HTTP MTTR, measured in Docker on a Linux x86-64 VM (not MacBook, not Azure). Do not turn missing data into zeros.

### 30. How would you preserve reproducibility?

Keep pinned, tested releases plus sanitized evidence, independent offline backups and annual clean rebuilds.

## 10 troubleshooting scenarios

### 1. The primary tunnel is up but the app fails.

Check healthy controls, routes to the app and reply path, then compare policy counters, DNS and MTU. Tunnel state alone is insufficient.

### 2. After disabling the primary, traffic still points there.

Check whether the fault withdrew BGP, whether a static route overrides it and whether forwarding changed. Compare to the alternate adjacency.

### 3. Backup works only in one direction.

Compare both FIBs and stateful logs, then validate policy/UDRs. Fix the proven discrepancy rather than disabling controls.

### 4. Cloud records resolve from Azure but not HQ.

Test HQ CoreDNS and inbound separately over UDP/TCP and inspect the relevant forwarding rule, linked zone and routes.

### 5. Cloud queries for office.test return SERVFAIL.

Test HQ authority directly, then resolver outbound rule and reachability. Confirm the suffix isn't bounced back to Azure.

### 6. Dev reaches a production DB unexpectedly.

Identify actual client/destination and effective path, check rule binding/state and counters. Remove a proven bypass, then rerun positive and negative probes.

### 7. Latency rose but Alertmanager is silent.

Compare sampling window to rule duration, Prometheus rule state, labels and routing/silencing. Separate non-trigger from non-delivery.

### 8. The same automated repair keeps firing.

Activate stop, retain attempts/incident keys, check cooldown and external verification. Escalate rather than adding retries.

### 9. A fresh M3 lab fails on one image.

Inspect arm64 manifest, guest architecture, disk and required kernel features. Substitute a pinned compatible native build; record the changed dependency.

### 10. Terraform tests passed but Azure peering traffic fails.

Confirm test mode was mocked, inspect real peering flags, route/NIC effective state and NSG policy; do not claim deployment success until measured.
