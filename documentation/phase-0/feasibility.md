# Phase 0 — Hardware assessment and feasibility

**Decision: do not install the full stack on the internal SSD yet.** The owner reports MacBook M3, Apple Silicon arm64, 8 GB unified RAM, 256 GB nominal SSD and 239 of 245 GB used (~6 GB free). That is insufficient margin for a Linux VM, image layers, build caches, captures, and host updates/swap. Apple Silicon supports Linux virtualization, but macOS version, actual free space, software already installed, and VM compatibility are unverified.

## Prerequisite checklist

- [ ] Back up personal data and verify the backup. Move large immutable files or the VM store to an external SSD; don't delete unknown system files or blindly prune volumes.
- [ ] Check `sw_vers`, `uname -m`, `sysctl -n hw.memsize`, and `df -h /`. Expect arm64 and roughly 8 GB; record actual values. Check Activity Monitor memory pressure before and during the lab.
- [ ] Clear **at least 8 GB free** before the core install, per the integrated lab's planning guidance; 25 GB is a more comfortable allowance for optional monitoring, caching and captures, not a measured requirement. If using an external SSD, use APFS, verify the selected VM runtime supports its path, and keep internal macOS swap/update headroom independently.
- [ ] Inventory Git, runtime, Terraform and any package manager with `command -v git docker colima orb terraform`; verify versions and licenses before pinning.
- [ ] Compare host routes, VPN routes and container/VM networks to the [address plan](../ip-addressing-plan.md). Do not install conflicting routes.
- [ ] In the Linux guest, verify arm64 Docker Engine, kernel IPsec/XFRM and VLAN support, and required capabilities; verify each pinned FRR, strongSwan and CoreDNS image has a linux/arm64 manifest (or build a pinned native arm64 image). Confirm shared mounts and permissions. No macOS-native Linux networking claim.
- [ ] Ask owner later, without delaying design: comfort with Linux CLI/network namespaces, Python testing, Terraform modules/state, weekly study time, Azure for Students eligibility/current balance, and available external storage. None is presumed.

## Runtime choice

The integrated lab uses Docker Compose v2.36+ and Docker Engine, not Containerlab. Docker Desktop for Apple Silicon is the documented Mac path and is unverified. An arm64 Linux VM or [Colima](https://github.com/abiosoft/colima) can be evaluated if the runtime exposes all needed kernel and Compose features. [OrbStack](https://orbstack.dev/pricing) may be lighter; verify licensing and capabilities, including XFRM, VLAN and macvlan. Check [Docker Desktop licensing](https://docs.docker.com/subscription/desktop-license/). If evaluating Containerlab separately, it would also require Linux. The available results were **measured in Docker on a Linux x86-64 VM (not MacBook, not Azure)**.

Start with roughly 2 vCPU and 2 GB guest memory for the core as a trial configuration, not a benchmark. Boot one HQ edge, Frankfurt and an emulated hub first; add the second edge/tunnel and one test endpoint per zone. Skip optional London initially; collect Prometheus briefly with bounded retention and run Grafana only when needed. Stop on sustained yellow/red host memory pressure or shrinking disk headroom. If the slim lab cannot run safely, iterate docs and mocked Terraform first, or move the Linux VM to an existing larger machine; smaller demos are not a passed full lab.

## Architecture and exit gate

Run the permanent lab offline on Linux; isolate routing, VPN and DNS from the owner's home network. Validate Terraform without Azure credentials; optionally deploy Azure for an approved, credit-covered window only and delete all chargeable dependencies. Publish the static portfolio on personal GitHub Pages once a remote exists, with an offline export. No paid licenses or permanent cloud resources. Azure is preferred; AWS is a future alternative, not concurrently deployed. See [HLD](../../architecture/high-level-design/README.md).

| Week | Milestone and acceptance gate | Practice / interview prompt |
|---|---|---|
| 1 | Verify host capacity, address conflicts and native guest compatibility | Digest vs tag: which makes a rebuild reproducible? |
| 2 | HQ, Frankfurt, VLANs, first-hop redundancy and OSPF | Trace an inter-VLAN packet; what does the default gateway actually do? |
| 3 | Redundant IPsec with BGP and allowlisted routes | Predict what happens if IPsec is up but BGP is down |
| 4 | Modular Azure configuration and mock validation | Identify which VPN assumptions a mock cannot validate |
| 5 | Conditional DNS and explicit permit/deny probes | Distinguish NXDOMAIN from timeout |
| 6 | Metrics, alert rules and bounded dry-run remediation | Explain why automation should not compete with BGP |
| 7 | Run FT-01–10 and optional approved Azure smoke test | Calculate MTTD from trial timestamps |
| 8 | Publish docs, site and recordings; restore the offline copy | Explain a trade-off in two minutes without claiming unmeasured gains |

Proceed only after storage and guest preflight; adjust dates around learning time and actual resources, not at the expense of tested core functionality.
