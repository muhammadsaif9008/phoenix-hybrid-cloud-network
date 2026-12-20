# Phoenix benchmark evidence

These are **recorded tests on an x86-64 Linux VM running Docker Compose**, not
Azure measurements or MacBook M3 measurements. Run `make monitor-up`, keep
`make monitor-collect` running in another terminal, and then run
`make benchmark` from a healthy lab. This intentionally interrupts the isolated
Docker project; stop unrelated test runners first.

Recorded with Linux 6.8.0-1060-aws, Docker Engine 29.10.0, Compose v5.8.0
and Python 3.10.12. The five FT-01 trials averaged **2.995 s detection**,
**3.605 s routing convergence**, and **4.184 s HTTP recovery**. All five
recovered, but averaged **43.083% ICMP loss** in the short fault window;
this was not a lossless transition.

| Artifact | Description |
|---|---|
| `results.json` / `results.csv` | Same per-trial records in JSON and CSV |
| `trial-details.json` | ICMP counts, HTTP sample counts, alerts, incident references, or rebuild time |
| `summary.json` | Scenario-level means for applicable metrics and successful trial percentage |
| `primary-failover.png` | Recorded FT-01 outcomes and recorded pre-fault baseline |

Use `test_id` and `trial` together when joining datasets.

## How timings are measured

The harness uses a monotonic clock. Its zero is immediately before fault
injection (or primary restoration for FT-07). Command and scheduling time are
included. Routing detection is the observed withdrawal of the selected
primary return route; convergence checks the replacement/primary return route
in consecutive polls. Service recovery is confirmed by repeated successful
probes, or by full post-rebuild checks for FT-10. Recovery is measured from
injection, not from detection. Alert scenarios use the first active match
from the local Alertmanager REST API, not the moment the fault was inserted.

ICMP and HTTP run independently from the employee container, at approximately
250 ms intervals, for the pre-fault baseline and during the trial. Packet
loss is missed ICMP replies divided by ICMP requests started within the trial's
observation window, up to one second after outcome verification, and is not a
steady-state SLA. HTTP interruption is the observed span from the first failed
HTTP probe to the first successful probe after the final failure. Zero means
no failure sampled, not proof of uninterrupted traffic. Null means not applicable
or unobserved. FT-09 succeeds when the controller rolls back and escalates;
no automatic service recovery is claimed. For FT-10, the provisioning time
starts at `make lab-up` and includes verification using pre-built local images.

To render the chart again with Python and matplotlib 3.10.9, run
`make benchmark-chart`. Never replace an unobserved value with an estimate.
