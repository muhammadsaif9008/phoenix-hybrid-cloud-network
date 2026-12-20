# Career and portfolio pack

Audience: cloud networking, network automation and network security internships or graduate roles in Hungary and the EU. Use the copy only for work you personally completed. Label design, local verification, mocked Azure and real Azure separately; never fill a placeholder from memory.

## CV description

Project Phoenix — designed a reproducible hybrid networking portfolio for a fictional multi-site enterprise, with an isolated local lab design, temporary Azure hub-and-spoke validation plan and a static evidence viewer.

### Three CV bullets — adapt to your own contribution

**Measured in Docker on a Linux x86-64 VM (not MacBook, not Azure).**

- Validated redundant BGP/IPsec across **five FT-01 trials**, with **2.995 s mean detection**, **4.184 s mean HTTP recovery** and **3.605 s mean routing convergence** ([recorded comparison](../evidence/benchmarks/primary-failover.png)).
- Validated scoped network policy and bidirectional DNS across three test zones, with **4.946 s** observed DNS recovery in FT-03 ([dashboard capture](../evidence/screenshots/grafana-local.png)).
- Exercised **14 trials across 10 fault scenarios**, including FT-09 rollback and escalation rather than auto-restoration ([incident report](../evidence/incident-reports/fc2082190f1942ca8e751175d5e24657.json)).

## LinkedIn project description

I designed Project Phoenix around a problem I expect to see in hybrid infrastructure: keeping private services reachable when a path drops, without broadening access or building an expensive always-on demo. The design pairs a local Compose lab with a time-boxed Azure validation plan and an evidence-driven portfolio. It covers BGP/IPsec, conditional private DNS, segmentation, monitoring and bounded recovery. Five failover trials were measured in Docker on a Linux x86-64 VM (not MacBook, not Azure); Azure Terraform was mock-tested only.

## Portfolio summary

A private cloud migration design for Budapest HQ and Frankfurt, with optional London. Open the topology, select a device, and compare preferred and alternate paths. The portfolio labels explanatory simulations, offers source documentation and publishes measured benchmarks only when they are available. The design target is €0 recurring cloud spend; live Azure verification is approval-gated. Recorded local results are linked from the site.

## Technical demo script

1. **0:00–0:30 — purpose:** introduce the business outage risk and name the environment: local, mocked or actual Azure.
2. **0:30–1:15 — topology:** inspect both BGP neighbors and routes from HQ; show the effective alternate next hop and correct private DNS answers. If infrastructure is absent, show the design only.
3. **1:15–2:30 — controlled fault:** from the isolated test harness trigger FT-01; show the event timeline, probe cadence, alert and backup path, not just router uptime.
4. **2:30–3:30 — restoration:** restore the preferred path, inspect return traffic and validate sustained application probes. If no records, say “Pending — awaiting measured results.”
5. **3:30–4:00 — evidence and trade-off:** show the per-trial table, sample count and realistic limitations. Explain why routing rather than a script performs ordinary failover.

[LinkedIn series](linkedin-posts.md) · [Interview Q&A](interview-qa.md) · [Five-minute explanation](five-minute-interview.md) · [Video scripts](video-scripts.md)
