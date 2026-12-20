# High-Level Design

Phoenix Global Technologies separates the permanent isolated lab, temporary approved Azure deployment and public static evidence. The design models link failure; it does not claim site or host redundancy.

[Engineering design notes](../../documentation/high-level-design.md)

## high level

[Mermaid source](../diagrams/high-level.mmd)

```mermaid
flowchart LR
  HQ["Budapest HQ and data centre"] ===|"Primary and backup VPN"| HUB["Hub: local emulator or Azure"]
  FRA["Frankfurt: fra"] --> HQ
  LON["London: reserved, no link"]
  HUB --> PROD["Production"]
  HUB --> DEV["Development"]
  HUB --> SHARED["Shared services"]
  LAB["Permanent isolated lab"] --> ARCH["Reviewed evidence export"]
  AZ["Temporary approved Azure"] --> ARCH
  ARCH --> PAGES["GitHub Pages and offline copy"]
```

## local lab

[Mermaid source](../diagrams/local-lab.mmd)

```mermaid
flowchart TB
  MAC["M3 arm64: planned path, unverified"]
  VM["Linux x86-64 VM: measured"]
  subgraph LINUX["Dedicated Linux Docker environment"]
    CL["Docker Compose + Engine"] --> F["FRR routers and VLAN bridges"]
    CL --> VPN["strongSwan + Linux XFRM"]
    CL --> DNS["CoreDNS and test services"]
    CL --> FW["nftables boundaries"]
    CL -.-> OBS["Optional staged monitoring"]
  end
  MAC -.-> LINUX
  VM --> LINUX
  SSD["SSD headroom or external SSD"] -.-> LINUX
```

## azure deployment

[Mermaid source](../diagrams/azure-deployment.mmd)

```mermaid
flowchart LR
  HQ["Site VPN peers"] <--> G["VPN Gateway: AS65515 / GatewaySubnet 10.20.2.0/24"]
  subgraph HUB["Hub VNet 10.20.0.0/16"]
    G
    FW["Azure Firewall: optional / 10.20.1.0/24"]
    IN["DNS inbound 10.20.3.4"]
    OUT["DNS outbound 10.20.4.0/24"]
  end
  HUB <-->|"Gateway transit where approved"| P["Prod VNet + NSGs + private endpoint"]
  HUB <-->|"Peering"| D["Dev VNet + NSGs"]
  HUB <-->|"Peering"| S["Shared VNet + NSGs"]
  IN --> Z["Linked private DNS zones"]
  OUT --> HQ
```

## security zones

[Mermaid source](../diagrams/security-zones.mmd)

```mermaid
flowchart LR
  E["Employees"] -->|"TCP 8080"| P["Production app"]
  D["Developers"] -->|"TCP 8080"| T["Dev app"]
  T --x|"Deny"| DB["Private production DB"]
  G["Guests"] --x|"Deny"| CORE["Internal network"]
  I["Public internet"] --x|"Deny"| DB
  M["manager"] -->|"TCP 9090"| EDGE["shared"]
  MON["Monitoring collector"] -->|"Scoped HTTP probe"| EXP["prod TCP 8080"]
```
