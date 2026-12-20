# Testing & Validation Report

**Measured in Docker on a Linux x86-64 VM (not MacBook, not Azure).** The [per-trial exports](../evidence/benchmarks/), [recorded chart](../evidence/benchmarks/primary-failover.png) and [Grafana capture](../evidence/screenshots/grafana-local.png) are historical, not live telemetry. The harness uses elapsed time from fault injection; for FT-07 it uses primary restoration. Null means unavailable/not applicable, not zero.

| Scenario | Trials | Detection, mean (s) | Recovery, mean (s) | Convergence, mean (s) |
|---|---:|---:|---:|---:|
| FT-01 primary VPN unavailable | 5 | 2.995 | 4.184 | 3.605 |
| FT-02 primary edge unavailable | 1 | 0.798 | 1.945 | 1.377 |
| FT-03 DNS unavailable | 1 | 1.641 | 4.946 | — |
| FT-04 increased latency | 1 | 5.958 | 12.480 | — |
| FT-05 app unavailable | 1 | 6.026 | 14.610 | — |
| FT-06 both paths unavailable | 1 | 7.746 | 14.286 | 10.402 |
| FT-07 primary restored | 1 | — | 3.127 | 3.127 |
| FT-08 drift | 1 | 7.336 | 13.648 | — |
| FT-09 unsuccessful remediation | 1 | 1.522 | — | — |
| FT-10 rebuild | 1 | 3.716 | 20.392 | — |

All 14 trials met their own scenario criteria. FT-09 success means rollback and escalation (7.931 s), **not** automatic restoration; FT-10 prebuilt-image provisioning took 16.674 s, separately from service recovery. FT-01 had 5/5 recoveries, mean ICMP loss **43.083%** within the short fault window and mean HTTP interruption **2.559 s**. This was not a lossless transition. See [trial details](../evidence/benchmarks/trial-details.json), [FT-03 incident](../evidence/incident-reports/0191457fa6874e3eaf7899200db57d01.json) and [FT-09 incident](../evidence/incident-reports/fc2082190f1942ca8e751175d5e24657.json).

The five recorded FT-01 trials meet the minimum sample count; their maximum detection was 3.374 s and maximum convergence was 3.945 s, both within the <10 s and <30 s targets. Across all scenarios, detection was below 10 s for 13 recorded values (max 7.746 s; FT-07 not applicable), and measured convergence was below 30 s for 8 values (max 10.402 s); 6 trials do not report convergence. Recovery timings for heterogeneous scenarios should not be used as a service-level guarantee. Retain unsuccessful trials, raw clocks, probe cadence and denominators in future runs.

## Final verification

“Verified locally” for infrastructure means Docker on a Linux x86-64 VM, **not MacBook or Azure**.

| Acceptance criterion | Status | Evidence or boundary |
|---|---|---|
| Reproducible local hybrid network | Verified locally | FT-10 rebuilt from prebuilt images; installation commands documented |
| Functional dynamic routing | Verified locally | Local connectivity and FT-01/02/07 |
| Redundant VPN connectivity | Verified locally | FT-01, FT-06 and FT-07 |
| Demonstrated network failover | Verified locally | Five FT-01 trials; backup and restore tracked |
| Bidirectional hybrid DNS | Verified locally | Local connectivity and FT-03 recovery |
| Network segmentation | Verified locally | Integrated compliance checks and isolated test doubles |
| Modular Azure Terraform implementation | Validated through mocked Terraform testing | Pinned modules and mock test suite |
| Azure configuration validation | Validated through mocked Terraform testing | Offline CI, no Azure API or managed behavior |
| Genuine Azure deployment where feasible | Designed but not deployed | Approval and eligible budget required |
| Monitoring dashboards | Verified locally | [Recorded Grafana capture](../evidence/screenshots/grafana-local.png), alert scenarios |
| Automated recovery | Verified locally | FT-03 bounded repair; FT-09 rollback and escalation |
| Measured benchmarks | Verified locally | 14 records; FT-01 through FT-10 |
| Complete engineering documentation | Verified locally | Phase 0, nine diagrams, fifteen engineering documents |
| Professional GitHub repository | Verified locally | Integrated source and reproduction instructions |
| GitHub Pages portfolio | Pending or blocked | Static build; public deployment requires Pages workflow enabled |
| Technical demonstration recordings | Pending or blocked | Scripts exist; no videos published |
| Offline backup and restoration plan | Designed but not deployed | [Preservation plan](preservation-strategy.md); owner restore rehearsal pending |
| Zero recurring cloud expenditure | Designed but not deployed | No Azure resources were provisioned; no active cloud dependency |
| Four-year maintenance strategy | Designed but not deployed | Schedule documented; future owner checks pending |
| Apple Silicon runtime (additional check) | Pending or blocked | M3 prerequisites not verified |
