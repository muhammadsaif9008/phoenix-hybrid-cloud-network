# Project Phoenix

Project Phoenix models a fictional enterprise migrating to a hybrid cloud.
The repeatable Docker lab is independent of Azure, and Terraform checks use
only mocked providers. No Azure infrastructure was provisioned.

## Engineering and portfolio

- [MacBook M3 feasibility](documentation/phase-0/feasibility.md) — 8 GB RAM and about 6 GB free; free disk space before installing.
- [High-level design](architecture/high-level-design/README.md) and [low-level design](architecture/low-level-design/README.md) — nine architecture diagrams.
- [Implementation guide](documentation/installation/README.md), [test report and acceptance](documentation/testing-and-validation-report.md), and [four-year preservation plan](documentation/preservation-strategy.md).
- [Career pack, interviews and video scripts](career/README.md).

Run `make preview-site` and open `http://localhost:8000/` for the interactive portfolio. Benchmarks were **measured in Docker on a Linux x86-64 VM (not MacBook, not Azure)**. See [site publishing instructions](site/README.md) for refreshing exports and hosting the site.

## Reproduce the lab

Use [Phase 0](lab/topology/phase-0.md) to check resources and host prerequisites.
On Linux, use Docker Engine with Compose v2.36+ and Python 3.10+. On an M3 Mac,
use Docker Desktop with native arm64 images; the M3 runtime is **not verified**.
Free additional disk space before installing Docker Desktop. Linux Docker
must support VLAN, macvlan, XFRM/IPsec, VRRP, nftables and netem. Mac support
depends on the Docker Desktop Linux VM exposing those kernel features.

```sh
make address-check
make lab-build
make lab-up
make lab-status
make connectivity compliance
```

Allow a few seconds for OSPF, the IKE tunnels and BGP to come up before testing.
`make lab-up` creates an ephemeral lab PSK in ignored `lab/.local/`; never
reuse that key elsewhere. The router image needs `NET_ADMIN`, `NET_RAW`,
and `SYS_ADMIN` (FRR zebra asks for it) in a dedicated Docker environment.
Do not run the lab on a shared Docker host. No diagnostic service uses host
networking or mounts the Docker socket. The core has 16 containers with
combined memory limits of 1.1 GiB; monitoring adds at most 560 MiB.

See [design constants](lab/topology/design-constants.yaml) for addresses and
[the lab design note](lab/README.md) for forwarding and fault isolation.

## Monitoring, recovery and evidence

```sh
make monitor-up
make monitor-collect           # Keep running in a separate terminal
make benchmark                 # Explicitly disrupts only the Phoenix lab
make unit
```

Grafana: [localhost:13000](http://localhost:13000/d/phoenix-network);
Prometheus: [localhost:19090](http://localhost:19090);
Alertmanager: [localhost:19093](http://localhost:19093). Alertmanager's local
receiver keeps alerts visible without forwarding to external destinations.
Stop the host collector with Ctrl+C before `make monitor-down lab-down`.
A [recorded Prometheus snapshot](monitoring/prometheus/sample-local.prom) shows
example values after the successful rebuild; it is not scraped as live data.

Review [recovery controls](automation/recovery/README.md) before opting in to
remediation. [Benchmarks](evidence/benchmarks/) report local Linux Docker trials;
the [Grafana capture](evidence/screenshots/grafana-local.png), [FT-01 chart](evidence/benchmarks/primary-failover.png), and [FT-03/FT-09 incidents](evidence/incident-reports/) share that scope. FT-01 (five trials) averaged 2.995 s detection, 4.184 s HTTP recovery and 3.605 s route convergence. Offline
`make terraform-check` runs formatting, provider schema validation and
mock-provider tests; see the [Azure notes](azure/README.md) for the separation
between validation and any future independently approved deployment.

## Verification scope

| Area | Status |
|---|---|
| Core networks, routing and access policy | Verified locally (x86-64 Linux Docker) |
| Monitoring, DNS recovery and failure benchmarks | See recorded results and incident reports |
| Azure templates | Mock-provider validation; not a live deployment |
| Genuine Azure deployment and M3 runtime | Pending or blocked |
