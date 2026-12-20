# Azure landing zone — mock validation only

Run `make terraform-check` from the repository root with Terraform 1.12.2.
The AzureRM provider is pinned to 4.40.0. Backend initialization is disabled for
this check, and the plan tests replace the provider completely. No account,
credentials, Azure deployment, ARM policy evaluations, VPN negotiation, or
service-side capability checks are involved. The test fixture uses documentation
IPs and non-secret dummy PSKs.

The `dev`, `prod`, and `shared` examples under `environments/` select a naming
and tagging context for the same hub and three-spoke blueprint. They are not
three mutually peered deployments. Their private ranges overlap by design;
run one landing zone at a time or redesign the ranges before connecting them.

The optional metered tier adds an active-active route-based VPN gateway, both
office peer connections, a firewall with deny-by-default egress policy, UDRs,
an Azure Private DNS Resolver forwarding only `office.test.` to HQ, a private
Blob endpoint, and a diagnostic workspace. Private DNS zones alone do not
deploy the sample local applications or their DNS records. Azure baseline
resources are not guaranteed free either; do not apply the baseline just
because the metered switch is off.

## Future separately approved deployment

The GitHub workflow does not run on push and remains disabled until the
repository variable `PHOENIX_ENABLE_AZURE` is explicitly set to `true`.
Do not set it for this project delivery. Before a future deployment, verify
regional SKU availability, Azure benefit/cost coverage, budget and teardown
deadline; require designated reviewers on `phoenix-azure-approved`. Set up a
least-privilege federated Azure identity restricted to that environment and
an existing locked-down Azure Blob state backend, with RBAC and no public
access. Firewall rules and identity/network access to that backend must be
tested separately. Set the workflow variables, register required Azure
resource providers outside this stack, and use ephemeral synthetic BGP peers.

Keep state and plans protected: VPN keys reside in state even when marked
sensitive. Do not publish state, plans, output from sensitive queries, or the
office keys. Capture sanitized evidence, run the `destroy` workflow with
the same environment and state key, then check the resource group, public
IPs and diagnostics for leftovers and review Cost Management. Remove the
separately provisioned backend only after verification and state-retention
review. No remote state backend or Azure resource was created here.
