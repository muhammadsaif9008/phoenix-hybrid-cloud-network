"""Bounded DNS recovery for the isolated Project Phoenix lab."""
import argparse
import json
import logging
import subprocess
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
COMPOSE = ("docker", "compose", "-f", str(ROOT / "lab/compose.yaml"))
LOG = logging.getLogger("phoenix.recovery")


def now():
    return datetime.now(timezone.utc).isoformat()


def docker(*args):
    return subprocess.run((*COMPOSE, *args), text=True, capture_output=True, timeout=10)


class Lab:
    def healthy(self):
        probe = docker("exec", "-T", "employee", "dig", "+short", "+time=1",
                       "+tries=1", "@10.10.20.53", "app.prod.cloud.test", "A")
        return probe.returncode == 0 and probe.stdout.strip() == "10.30.10.10"

    def stopped(self):
        result = docker("ps", "--all", "--format", "json", "hqdns")
        result.check_returncode()
        rows = [json.loads(line) for line in result.stdout.splitlines()]
        return len(rows) == 1 and rows[0]["Service"] == "hqdns" and rows[0]["State"] == "exited"

    def start(self):
        docker("start", "hqdns").check_returncode()

    def rollback(self):
        docker("stop", "hqdns").check_returncode()


@dataclass
class Incident:
    incident_id: str
    component: str
    detected_at: str
    status: str = "escalated"
    attempts: int = 0
    rollback: str = "not_required"
    finished_at: str | None = None
    details: str = ""


@dataclass
class Policy:
    apply: bool
    attempts: int
    cooldown: float
    control_dir: Path

    def may_change(self):
        return self.apply and not any(
            (self.control_dir / name).exists() for name in ("manual-override", "emergency-stop")
        )


def recover(lab, policy, *, sleep=time.sleep):
    if lab.healthy():
        return None

    incident = Incident(uuid4().hex, "hqdns", now())
    LOG.warning("%s DNS forwarding probe failed", incident.incident_id)
    changed = False
    try:
        if not policy.may_change():
            incident.status = "manual" if policy.apply else "dry_run"
            incident.details = "No changes made; investigate DNS reachability."
            return incident
        if not lab.stopped():
            incident.details = "DNS container is not in the approved exited state."
            return incident

        for attempt in range(1, policy.attempts + 1):
            if not policy.may_change():
                incident.details = "Manual override or emergency stop set."
                break
            incident.attempts = attempt
            LOG.warning("%s start hqdns, attempt %s", incident.incident_id, attempt)
            changed = True
            lab.start()
            sleep(policy.cooldown)
            if policy.may_change() and lab.healthy():
                incident.status = "recovered"
                incident.details = "Confirmed a successful query through both resolvers."
                return incident
            LOG.warning("%s verification failed; restoring pre-action stopped state", incident.incident_id)
            lab.rollback()
            changed = False
            incident.rollback = "completed"
            incident.details = "DNS verification failed after starting hqdns."
            if attempt < policy.attempts:
                sleep(policy.cooldown)
    except (subprocess.SubprocessError, ValueError, OSError) as error:
        incident.details = f"Recovery command failed ({type(error).__name__})."
    finally:
        if changed and incident.status != "recovered":
            try:
                lab.rollback()
                incident.rollback = "completed"
            except (subprocess.SubprocessError, OSError):
                incident.rollback = "failed"
        incident.finished_at = now()
        LOG.warning("%s status=%s rollback=%s", incident.incident_id, incident.status, incident.rollback)
    return incident


def save(directory, incident):
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{incident.incident_id}.json"
    path.write_text(json.dumps(asdict(incident), indent=2) + "\n")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="allow only the approved hqdns start")
    parser.add_argument("--attempts", type=int, choices=(1, 2, 3), default=1)
    parser.add_argument("--cooldown", type=float, default=1)
    parser.add_argument("--control-dir", type=Path, default=ROOT / "automation/recovery/state")
    parser.add_argument("--report-dir", type=Path, default=ROOT / "evidence/incident-reports")
    parser.add_argument("--watch", action="store_true", help="monitor until interrupted; one action sequence per outage")
    args = parser.parse_args()
    if not 0.5 <= args.cooldown <= 60:
        parser.error("cooldown must be between 0.5 and 60 seconds")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    lab = Lab()
    policy = Policy(args.apply, args.attempts, args.cooldown, args.control_dir)
    incident = None
    while True:
        try:
            if incident is None:
                incident = recover(lab, policy)
                if incident:
                    print(save(args.report_dir, incident), flush=True)
            elif lab.healthy():
                incident = None
        except (subprocess.SubprocessError, OSError):
            LOG.error("Probe execution unavailable; no action taken")
            if not args.watch:
                return 2
        if not args.watch:
            return 1 if incident and incident.status not in {"recovered", "dry_run"} else 0
        time.sleep(args.cooldown)


if __name__ == "__main__":
    raise SystemExit(main())
