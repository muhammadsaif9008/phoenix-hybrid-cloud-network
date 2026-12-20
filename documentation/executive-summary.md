# Executive Summary

Phoenix Global Technologies is a fictional business migrating workloads from Budapest HQ and its data centre to Azure while connecting a simulated Frankfurt branch and optional London branch. Fragile connectivity, inconsistent access rules, manual recovery and poor visibility put private applications at risk.

Project Phoenix designs a hub-and-spoke landing zone with segmented workloads, two routed VPN paths, hybrid DNS and controlled service recovery. The permanent implementation is an isolated Linux lab, the cloud footprint is temporary and approval-gated, and the public portfolio is static. The local lab must work when Azure is absent.

The business acceptance goals are continuity during a single link failure, least-privilege access across sites and a reproducible rebuild. Proposed detection and routing restoration targets are under 10 s and 30 s, respectively; the five recorded primary failover trials met both targets. No billable resources may be deployed without explicit approval. Results were **measured in Docker on a Linux x86-64 VM (not MacBook, not Azure)**. Azure is mock-validated only. See the [acceptance table](testing-and-validation-report.md#final-verification).
