# Five technical LinkedIn posts

## 1 — A portfolio designed not to need cloud credits
A hybrid-cloud portfolio should outlast a student subscription. Project Phoenix separates an offline Linux lab, optional temporary Azure verification and a static site. This makes it possible to explain the architecture even when Azure is off. On an M3 with 8 GB and six free GB, I planned storage headroom and staged arm64 workloads before installing. Where do you draw the line between a realistic lab and an overbuilt demo?

## 2 — A VPN can be up while the application is down
Project Phoenix separates the underlay, IPsec state, BGP sessions, FIB and application probes. Any one green check can coexist with an outage at another layer. The two-path design checks return routes as well as forward routes: forcing preference on one side cannot prove symmetry. Five FT-01 trials measured in Docker on a Linux x86-64 VM (not MacBook, not Azure) averaged 3.605 s to route convergence and 4.184 s to HTTP recovery; the transition was not lossless.

## 3 — A DNS design that knows when to stop forwarding
HQ owns office.test; cloud workload zones own their respective .test suffixes. Each conditional rule forwards only to the authority for that suffix. For troubleshooting I compare a direct authority query with the usual client path, plus TCP fallback. The key distinction is that an authoritative negative answer, a loop and a transport timeout require different fixes.

## 4 — Why my recovery workflow should not rewrite routes
Routing protocols already own ordinary path selection. The proposed recovery workflow watches the effects, records an incident and runs a bounded action only for approved known faults. Dry-run, cooldown, rollback, a stop switch and external verification are part of the design, not optional extras. The most important output of an uncertain diagnosis is an escalation with evidence.

## 5 — Failover numbers should come with a denominator
Project Phoenix separates fault-to-alert, fault-to-route-stability and fault-to-sustained-application success. A fast route change does not necessarily mean a fast service recovery. The evidence format preserves failed trials and missing times instead of replacing either with a zero. The site now shows 14 trials measured in Docker on a Linux x86-64 VM (not MacBook, not Azure). FT-09 counts as successful because rollback and escalation worked, not because service recovered.
