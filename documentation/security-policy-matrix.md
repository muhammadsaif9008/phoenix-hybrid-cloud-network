# Security Policy Matrix

These nftables probes cover the local Docker lab, not Azure NSGs or Firewall. The database is an HTTP test double; public is an isolated lab container.

| Source | Destination | Local policy |
|---|---|---|
| employee | prod at 10.30.10.10 TCP 8080 | Allow |
| developer | dev at 10.40.10.10 TCP 8080 | Allow |
| prod | database at 10.30.10.11 TCP 5432 | Allow |
| dev | database TCP 5432 | Deny |
| guest | prod TCP 8080 | Deny |
| manager | shared at 10.50.10.10 TCP 9090 | Allow |
| employee | shared TCP 9090 | Deny |
| public | database TCP 5432 | Deny |
| shared | prod TCP 8080 | Allow |

`make compliance` checks these probes and nonzero drop counters. Keep DNS scoped to valid forwarders and administration to approved sources. Validate Azure effective policies and both route directions separately if deployed.
