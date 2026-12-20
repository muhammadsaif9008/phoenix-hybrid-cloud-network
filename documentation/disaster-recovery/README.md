# Disaster Recovery Runbook

**Trigger:** lab corruption, failed remediation, lost host or lost public site. Objectives are planning goals: restore a dated last-known-good release; minimize evidence loss by archiving each accepted run. FT-10 measured a 16.674 s prebuilt-image provisioning interval in Docker on a Linux x86-64 VM (not MacBook, not Azure); it does not establish a disaster restore time or data-loss guarantee.

1. Declare incident and switch automation to stop/dry-run. Preserve read-only logs, route/DNS snapshots and current evidence if safe; record UTC time and known impact. Prevent changes to the backup copy.
2. Choose a known-good release and verify its SHA-256 manifest against the independently retained copy. Restore to an isolated Linux guest with approved free space. Bring up the clean underlay, OSPF and eBGP/IPsec, then DNS/security, then monitoring, then controlled automation. Never import private keys or cloud state from a public archive.
3. Check two-way route reachability, intended DNS answers and denies, then run an FT-01 smoke trial and alert tests. If a gate fails, keep automation stopped, revert to the preceding stable tag if justified and escalate with evidence.
4. Restore the static site separately. Serve the archived site over localhost; verify landing page, data views and local doc links. Only publish sanitized files and verify canonical links; don't restore deleted Azure infrastructure as a site dependency.
5. Document elapsed time and data gaps. Close after an owner reviews validation and allows automation to exit dry-run.
