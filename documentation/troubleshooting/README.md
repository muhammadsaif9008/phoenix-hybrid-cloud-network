# Troubleshooting Guide

Begin with affected source, destination, start time, environment, and whether the alternate path works. Capture redacted state before changes, change one variable at a time and rerun the affected probe.

| Symptom | Read-only checks | Decision |
|---|---|---|
| Docker mount/exec fails on M3 | Guest `uname -m`, `docker info`, manifest platform, disk and capabilities | Use compatible Linux/arm64 image/guest; don't switch whole lab to x86 by default |
| No tunnel | Check underlay peers, system clocks, intended IKE negotiation and XFRM state | Correct local parameters or route; don't disclose key material |
| Tunnel up, BGP Idle | Check peer IP, local AS, reachability and TCP 179 allowlist | Verify session binding and policy before tuning timers |
| Routes present but app fails | Compare forward/return FIB and policy counters, small vs large probes | Isolate route asymmetry, ACL or MTU; don't broadly allow all traffic |
| DNS timeout | `dig @10.10.20.53 app.prod.cloud.test`; direct inbound query; repeat with `+tcp` | Separate reachability, forwarder status and TCP fallback |
| DNS NXDOMAIN or SERVFAIL | Check exact suffix, authority, private-zone links, caches and forwarding rule ownership | NXDOMAIN differs from transport failure; remove loops before rechecking |
| Deny test unexpectedly succeeds | Confirm flow's effective route, binding, existing state and rule counters | Find bypass or broad permit; don't accept result from wrong zone |
| Alert does not fire | Compare scrape and rule intervals, labels and source probe | Fix metric ingestion or rule match; preserve timeline |
| Automated repair repeats | Review attempts, cooldown, incident key and stop flag | Stop automated changes and escalate with log |
| Azure unexpected resource/cost | Don't provision more; inspect authorized deployment scope and receipts | Follow approved teardown and reconcile chargeable dependencies |

Repeat read-only checks and service probes after remediation; log expected vs actual and preserve scope-specific evidence.
