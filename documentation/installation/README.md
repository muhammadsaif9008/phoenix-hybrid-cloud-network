# Implementation Guide

Complete the [Phase 0 gates](../phase-0/feasibility.md). Use a dedicated Linux Docker host or a compatible Docker Desktop Linux VM; the M3 path is unverified. Install Git, make, Docker Compose v2.36+ and Python 3.10+. Verify VLAN, macvlan, XFRM, VRRP, nftables and netem. Run from repository root:

```sh
make address-check
make lab-build
make lab-up
make lab-status
make connectivity compliance
```

Expect 16 core containers and successful connectivity and access probes. Wait for OSPF, IKE and BGP to establish. `lab-up` creates an ephemeral lab-only credential under ignored `lab/.local/`; do not reuse it or run on a shared Docker host.

Run `make monitor-up`, keep `make monitor-collect` running separately, and run `make benchmark` only on the isolated lab. Review [the recovery controls](../../automation/recovery/README.md) before enabling remediation. Stop the collector before `make monitor-down lab-down`.

Run `make terraform-check` with Terraform 1.12.2 for formatting, backend-disabled initialization, validation and mock tests. No Azure credentials or apply needed; provider downloads may require internet. Any real deployment requires independent approval, price and state checks.

Run `make preview-site` and open `http://localhost:8000/` without a running lab or Azure. Refresh downloadable copies with `make site-docs`. Stop on a failed prerequisite and see the [troubleshooting guide](../troubleshooting/README.md).
