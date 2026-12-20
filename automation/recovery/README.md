# Recovery controls

The host controller checks the HQ resolver by querying `app.prod.cloud.test`
through it. It only starts `hqdns` if Docker reports that exact Phoenix Compose
service exited. Failed verification stops it again and records an escalation;
a running but unhealthy resolver requires operator review. Routing protocols
handle routing failures; the automation never changes routing.

- `python3 automation/python/recover.py`: one probe, dry run.
- `python3 automation/python/recover.py --watch`: continuous dry run.
- `python3 automation/python/recover.py --watch --apply`: enable bounded
  remediation. The agent must observe health before acting on another outage.
- Create `automation/recovery/state/manual-override` to suspend remediation
  or `automation/recovery/state/emergency-stop` to halt actions and let the
  controller roll back an unverified change. Remove only after operator review.
- `ansible-playbook -i localhost, automation/ansible/dns-recovery.yml` runs dry; opt in
  with `-e phoenix_apply=true`. Check mode never starts a container.

The agent needs local Docker access. Do not expose Docker over the network
or mount its socket in a service. Change `--report-dir` for a long-lived
agent so fresh run output does not mix with committed benchmark evidence.
