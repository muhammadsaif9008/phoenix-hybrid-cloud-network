# Low-Level Design

The local diagrams describe the integrated Docker design; live Azure remains unverified. For interface allocations, verification and operational boundaries, see the engineering LLD. Matching local and Azure intent does not imply implementation parity.

[Engineering design notes](../../documentation/low-level-design.md)

## logical topology

[Mermaid source](../diagrams/logical-topology.mmd)

```mermaid
flowchart LR
  LAN["HQ VLANs 10 / 20 / 30 / 40 / 80"] --> A["hq1: AS65010"]
  LAN --> B["hq2: AS65010"]
  A <-->|"OSPF underlay / gateway redundancy"| B
  A <-->|"10.250.0.0/30"| H["azhub: AS65515"]
  B <-->|"10.250.0.4/30"| H
  F["fra: AS65060"] <-->|"10.250.1.4/30"| A
  F <-->|"10.250.1.8/30"| B
  L["London AS65070: reserved, no tunnel"]
  H --> S["Prod / Dev / Shared: 10.30 / 10.40 / 10.50"]
  M["Management: 10.80.10.0/24"] -.-> A
  M -.-> B
```

## routing flow

[Mermaid source](../diagrams/routing-flow.mmd)

```mermaid
flowchart LR
  C["HQ employee"] --> V["First-hop virtual gateway"]
  V ==>|"Preferred"| A["hq1"]
  V -.->|"Standby"| B["hq2"]
  A -.->|"OSPF path if hq1 remains VRRP master"| B
  A ==>|"Primary IPsec / BGP"| H["Hub selection and route policy"]
  B -.->|"Backup IPsec / BGP"| H
  H --> APP["prod TCP 8080"]
  APP -.->|"Validate return FIB"| H
```

## dns resolution

[Mermaid source](../diagrams/dns-resolution.mmd)

```mermaid
flowchart LR
  HQ["HQ client"] --> D["hqdns / CoreDNS 10.10.20.53"]
  D -->|"prod.cloud.test / shared.test"| I["azdns locally / inbound 10.20.3.4"]
  I --> P["Linked cloud private zones"]
  A["Cloud client"] --> O["Azure resolver / outbound rules"]
  O -->|"office.test only"| D
  D --> Z["Local office.test authority"]
  A --> P
```

## failure recovery

[Mermaid source](../diagrams/failure-recovery.mmd)

```mermaid
flowchart TD
  S["Detect isolated fault and record incident"] --> Q{"Routing fault?"}
  Q -->|Yes| R["BGP / OSPF selects reachable path"]
  Q -->|No| P{"Allowlisted action approved?"}
  R --> V{"Sustained service probes pass?"}
  P -->|No| E["Escalate; preserve evidence"]
  P -->|Yes| C["Check stop, attempts and cooldown"]
  C -->|"Allowed"| A["Run allowlisted hqdns restart"]
  C -->|"Not allowed"| E
  A --> V
  V -->|Yes| L["Record timeline and validate stability"]
  V -->|No| E
  A -->|"Failed change"| RB["Rollback then escalate"]
  RB --> E
```

## monitoring automation

[Mermaid source](../diagrams/monitoring-automation.mmd)

```mermaid
flowchart LR
  T["Routers / tunnel / DNS / app / host signals"] --> P["Local Prometheus"]
  P --> G["Grafana OSS"]
  P --> A["Alertmanager"]
  A --> R["Python incident workflow"]
  R --> GATE["Dry-run / allowlist / stop / cooldown"]
  GATE --> AN["Approved recovery action; Ansible manual option"]
  AN --> V["Probe, log, rollback or escalate"]
  V --> E["Redacted evidence export"]
```
