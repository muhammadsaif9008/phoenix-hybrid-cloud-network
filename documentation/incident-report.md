# Incident Report — Template

**Measured in Docker on a Linux x86-64 VM (not MacBook, not Azure).** In [FT-03](../evidence/incident-reports/0191457fa6874e3eaf7899200db57d01.json), the controller restarted hqdns once and confirmed queries through both resolvers. In [FT-09](../evidence/incident-reports/fc2082190f1942ca8e751175d5e24657.json), DNS verification failed after one attempt; rollback completed and the incident was escalated. Use this template for future isolated exercises.

| Field | To record |
|---|---|
| Incident / trial | ID, FT scenario, release tag, environment, date and operator |
| Scope and severity | Affected users/services, route/DNS impacts, isolated blast radius |
| Trigger and detection | UTC and monotonic timestamps; alert labels, fault action and probe cadence |
| Timeline | Fault, detection, route changes, remediation/rollback, recovery verification |
| Evidence | Redacted logs, route/SA snapshots, probe results, exported graphs |
| Diagnosis | Confirmed cause vs hypotheses; evidence that rules out alternatives |
| Response | Automatic routing behavior; any approved remedy, attempts, stop and rollback |
| Recovery | Service probes, sustained success window and remaining gaps |
| Follow-up | Owner, deadline, acceptance check and preventive action |

Close only after known-good state is restored or the incident is explicitly escalated. If a metric cannot be observed, report it as missing and why.
