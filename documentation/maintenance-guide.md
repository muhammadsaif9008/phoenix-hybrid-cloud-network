# Maintenance Guide

The owner maintains a personal GitHub repository and release history independent of university accounts. Use a stable tag only after a clean rebuild and evidence review. Pin OS image/version, Terraform providers and lock file, Docker Engine/Compose and image digests; review updates on a branch with a clean-room test. Export Grafana dashboards, alert rules and sanitized recorded evidence before changing dependencies.

| Frequency | Action |
|---|---|
| Each release | Review no secrets or unsupported claims; generate archive + checksums; copy to separate storage; verify app/site against the tag |
| Every six months | Verify site, doc links and recordings; rehearse offline playback |
| Every year (years 1–4 and onward) | Rebuild local lab on a supported Linux host; verify arm64 separately, validate compatibility and no-charge workflows, review free hosting terms, preserve tested stable tag and two independent copies |
| After migration or fault | Update manifest, run smoke tests and acceptance table, check rollback and cost state |

See [four-year preservation strategy](preservation-strategy.md) and [DR runbook](disaster-recovery/README.md).
