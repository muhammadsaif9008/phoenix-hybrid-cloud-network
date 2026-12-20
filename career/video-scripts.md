# Demonstration video scripts

Scripts only; recordings are pending. The available captures and measurements were recorded in Docker on a Linux x86-64 VM (not MacBook, not Azure). Add captions. Before release remove account IDs, credentials, endpoint secrets and personal data. Label every capture as local, mocked or Azure. If Azure is unavailable, replace portal footage with a labelled design view. Do not publish placeholders as results.

## Video 1 — Recruiter overview (2:30)

| Time | On screen | Narration cue |
|---|---|---|
| 0:00–0:30 | Title and business problem | Private services should outlast a single path failure. |
| 0:30–1:05 | Interactive topology | Explain Budapest/Frankfurt and isolated Azure spokes; highlight both paths. |
| 1:05–1:35 | Approved redacted Azure evidence, or labelled design | Name exactly which environment and managed services were validated. |
| 1:35–2:10 | Evidence chart and scope | Show the five recorded FT-01 trials and distinguish mean detection (2.995 s), convergence (3.605 s) and HTTP recovery (4.184 s). |
| 2:10–2:30 | Repository and reproducibility | Link design, approvals, evidence and offline restore. |

## Video 2 — Technical walkthrough (10:00)

| Time | On screen | Narration cue |
|---|---|---|
| 0:00–1:30 | Logical IP/topology view | Trace HQ VLANs, gateways, OSPF and site ASNs. |
| 1:30–3:00 | Peer/session and FIB checks | Follow BGP over both IPsec paths and the return route. |
| 3:00–4:30 | Integrated Terraform module tree and mock output | Explain provider pins and what validate and mocks do not prove. |
| 4:30–5:45 | Redacted Azure topology, if deployed | Explain peerings, effective routes and managed differences. |
| 5:45–7:15 | Resolver and security probes | Show one approved and one denied flow and queries from both sides. |
| 7:15–8:45 | Monitoring and incident gates | Explain probe cadence versus alert rules, dry-run and escalation. |
| 8:45–10:00 | Cleanup and versioned evidence | Show approved deletion verification when relevant and summarize limitations. |

## Video 3 — Failure and recovery (4:00)

| Time | On screen | Narration cue |
|---|---|---|
| 0:00–0:45 | Healthy local or approved Azure baseline | Describe FT-01, probe interval, clock and two healthy paths. |
| 0:45–1:25 | Controlled fault and first alert | Mark fault time; show actual alert and active route. |
| 1:25–2:20 | Alternate route and app probe | Show route restoration vs sustained application success; report only measured times. |
| 2:20–3:05 | Preferred path restored | Validate stable reconvergence and check the return path without unnecessary manual changes. |
| 3:05–4:00 | Incident report and trial data | Cover detection, convergence, interruption and outcome; show rollback/escalation branch if relevant. |

Keep the canonical captioned local copies alongside the release manifest, then add relative video paths to the portfolio when approved.
