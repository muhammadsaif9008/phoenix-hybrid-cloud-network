# Five-minute architecture explanation

**0:00–0:45 — business:** “Phoenix Global Technologies wants to move private applications into Azure without making Budapest HQ or Frankfurt depend on a single path. I design to restore service after one path failure while denying unnecessary cross-zone access.”

**0:45–1:30 — environments:** “The permanent Compose lab is isolated in Linux; macOS/arm64 is a planned, unverified path. Real Azure, if approved, tests managed services for a limited period; Terraform mocks exercise configuration only. The static site reads redacted exports. It does not need a live cloud account or backend.”

**1:30–2:30 — packet walk:** “A Budapest employee reaches the production app over HTTP TCP 8080 in the local lab. The host uses a redundant first hop, the edge advertises authorized prefixes using BGP across route-based IPsec, and the hub routes to the production spoke. HQ OSPF supports internal reachability. After failure I check the backup next hop and return FIB, not just a green tunnel status.”

**2:30–3:15 — trust and DNS:** “CoreDNS forwards cloud test suffixes to the inbound resolver while cloud outbound rules send only office.test to HQ. The production database is private. I demonstrate specific approved flows and explicit denies, including development to production DB.”

**3:15–4:15 — failure:** “Alerting observes the fault and operations verify sustained service recovery. Ordinary routing failover is handled by routing. Service remediation must be allowlisted, limited, logged and stoppable. Detection, convergence and application restoration have separate timestamps.”

**4:15–5:00 — outcome and trade-off:** “A shared local VM proves logical path behavior, not independent hardware availability. Targets are under ten seconds to detection and thirty to routing recovery, with at least five primary failovers. All five FT-01 trials recovered, with 2.995 s mean detection, 4.184 s mean HTTP recovery and 3.605 s mean convergence. Short-window ICMP loss averaged 43.083%. These were measured in Docker on a Linux x86-64 VM (not MacBook, not Azure). The long-lived deliverable is a pinned offline release and a static page, not a cloud bill.”
