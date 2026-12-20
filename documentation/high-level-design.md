# High-Level Design

The [canonical HLD](../architecture/high-level-design/README.md) embeds the architecture, local deployment, Azure deployment and security diagrams. Build the solution as independent local, temporary Azure and presentation layers; the static site reads exported evidence and never connects to live infrastructure.

**Availability boundaries:** the two paths demonstrate logical redundancy in one Linux guest, not physical site resilience. Azure-managed gateways, Azure Firewall, resolver, NSGs and private endpoints have no one-to-one local implementation. Azure deployment, when authorized, must validate each actual service separately.

**Trust boundaries:** Azure management and lab management are control planes; neither is public. User-to-workload flows follow the [approved policy](security-policy-matrix.md). The lab and public site do not share credentials, routes or a telemetry channel. The shared-services spoke is not a transit path. The local implementation uses Docker Compose; the [local evidence](testing-and-validation-report.md) does not validate Azure.

**Review gates:** host capacity and conflicts (Phase 0), local route and policy checks, mocked Azure validation, optional approved Azure validation and cleanup, then evidence release. A failed gate leaves dependent capabilities pending.
