# Phase 0 — feasibility and prerequisites

The owner's MacBook M3 is Apple Silicon (arm64), with 8 GB RAM and about
6 GB currently free. The macOS version, virtualization setup, Docker installation,
student credit eligibility, learning time, Linux/Python proficiency, and Terraform
experience were not reported. None is assumed. Docker Desktop for Apple Silicon
is the documented Mac path; it provides the Linux networking kernel that macOS
does not. Use native arm64 images, not Rosetta or amd64 emulation.

| Resource | Core lab planning allowance | Recommendation |
|---|---:|---|
| Docker Linux VM memory | 2 GB | Leave about 6 GB for macOS and other processes |
| Core images, cache, and writable layers | 1 GB | Budgeted, not measured on the Mac |
| Monitoring images and retained metrics | 2 GB extra | Optional; stop it when not needed |
| Terraform binaries/provider cache | 1.5 GB extra | Validate in CI instead on a tight disk |
| Free disk before starting | 8 GB recommended | Free at least 2 GB more before local installation; otherwise use Linux CI/VM |

Do not install a full network-appliance VM suite on this Mac. Run core lab and
monitoring separately if memory is constrained. CPU architecture alone does not
guarantee that Docker Desktop exposes the Linux XFRM, VLAN, and VRRP features:
verify local startup and the connectivity suite before relying on a demonstration.
Do not mount the Docker socket into a workload.

The validation host is x86_64 Linux with 31 GiB RAM and ample disk. Before design,
its IPv4 routes were the 172.16.255.0/30 uplink and Docker's 172.17.0.0/16 bridge.
Neither overlaps the design. Re-run the overlap check on each host with its VPN
connected, and verify corporate VPN ranges before using a managed device.

## Architecture choice

Docker Compose gives Linux and Docker Desktop the same orchestrator without a
separate Containerlab host install. Tagged VLANs enforce HQ Layer 2 separation;
VRRP provides a movable default gateway and OSPF shares connected routes and a
path between HQ edges. Two XFRM interfaces carry eBGP over independent IPsec
security associations. BGP preference keeps a single primary route in steady
state. CoreDNS forwards only designated private zones; authoritative zones don't
forward back. nftables applies a default-deny forwarding policy for test workloads.
The emulated Azure hub is not a managed Azure VPN Gateway or Azure Firewall.

## Prerequisites and milestones

1. Confirm Docker Engine/Desktop and Compose v2.36+ (interface naming is required),
   Python 3.10+, make, git, free storage, and no conflicting routes.
2. Verify VLAN, VRRP, OSPF, IPsec, and BGP reachability; test DNS and policy.
3. Add health checks and bounded recovery, then run repeatable isolated faults.
4. Validate pinned Azure Terraform with a mocked provider; keep deployment off.
5. Preserve local evidence and document the unverified Mac and Azure paths.

All local components run without a cloud account or paid licence. Azure
eligibility is not needed for the €0 baseline and no Azure resources are created.
