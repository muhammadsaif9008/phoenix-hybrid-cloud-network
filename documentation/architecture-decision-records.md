# Architecture Decision Records

These decisions describe the baseline; supersede rather than edit history after implementation.

| ADR | Decision and rationale | Alternatives and consequence | Revisit when |
|---|---|---|---|
| 001 | Local lab is permanent; Azure is time-boxed; Pages is static | Always-on Azure would be closer to production but violates cost/credit independence | A long-term funded environment is explicitly approved |
| 002 | Docker Compose in Linux; native arm64 is a planned M3 path | x86 emulation increases cost on 8 GB; Containerlab would add an orchestrator install | Native images or required guest capabilities are unavailable |
| 003 | Routing protocols own failover; automation verifies and repairs only approved service faults | Script-driven route edits risk racing convergence | A known fault requires a reviewed new procedure |
| 004 | Conditional private DNS by suffix, with distinct ownership | Global forwarding is easy to configure but creates loops and broad trust | A legitimate new private zone needs cross-boundary resolution |
| 005 | Policy allowlists and dedicated zones | Flat networking reduces config but hides deny-path evidence | New business flows are approved and mapped to probes |
| 006 | Export evidence as static JSON/CSV and recorded images; no live dashboard iframe | Live metrics require continuing hosting and risk leaking internal data | A redacted recorded view can be added without runtime dependency on the lab |
| 007 | Optional real services staged by cost and coverage | Mock validation is cheap but cannot prove cloud SKUs, quota, peering, VPN, or resolver behavior | Credit eligibility, safety controls and approval are established |
