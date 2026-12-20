"""Run disruptive, synthetic failures against only the Phoenix Compose project."""
import argparse
import csv
import json
import platform
import subprocess
import sys
import threading
import time
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
COMPOSE = ("docker", "compose", "-f", str(ROOT / "lab/compose.yaml"))
IP = "10.30.10.10"
ENV = f"{platform.system()} {platform.machine()}, Docker Compose local emulation; not Azure or macOS"
INTERVAL = 0.25
SCENARIOS = {
    "FT-01": "Primary VPN tunnel unavailable",
    "FT-02": "Primary router unavailable",
    "FT-03": "DNS service unavailable",
    "FT-04": "Increased network latency",
    "FT-05": "Application service unavailable",
    "FT-06": "Both network paths unavailable",
    "FT-07": "Primary connection restored",
    "FT-08": "Known MTU configuration deviation",
    "FT-09": "Recovery verification unsuccessful",
    "FT-10": "Infrastructure rebuilt",
}
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def run(*args, check=True, timeout=30):
    return subprocess.run(args, cwd=ROOT, text=True, capture_output=True, check=check, timeout=timeout)


def compose(*args, **kwargs):
    return run(*COMPOSE, *args, **kwargs)


def execute(service, *args, **kwargs):
    return compose("exec", "-T", service, *args, **kwargs)


def dns():
    query = execute("employee", "dig", "+short", "+time=1", "+tries=1",
                    "@10.10.20.53", "app.prod.cloud.test", "A", check=False)
    return query.returncode == 0 and query.stdout.strip() == IP


def http():
    result = execute("employee", "curl", "--noproxy", "*", "-fsS", "--max-time", "0.35",
                     f"http://{IP}:8080/", check=False)
    return result.returncode == 0 and result.stdout.strip() == "Project Phoenix service ready"


def ping():
    return execute("employee", "ping", "-c", "1", "-W", ".18", IP, check=False).returncode == 0


def vpn_link(node, number, value):
    execute(node, "ip", "link", "set", f"vpn{number}", value)


def route(device):
    result = execute("azhub", "ip", "-j", "route", "get", "10.10.10.10", check=False)
    return result.returncode == 0 and json.loads(result.stdout)[0].get("dev") == device


def primary_service():
    return route("vpn101") and http() and dns()


def api(port, path):
    try:
        with OPENER.open(f"http://127.0.0.1:{port}{path}", timeout=2) as response:
            return json.load(response)
    except (OSError, ValueError):
        return None


def notified(name, severity="warning"):
    alerts = api(19093, "/api/v2/alerts")
    return any(a["labels"].get("alertname") == name and a["labels"].get("severity") == severity
               and a["status"]["state"] == "active" for a in alerts or [])


def monitoring_ready():
    payload = api(19090, "/api/v1/query?query=time()-phoenix_collected_timestamp_seconds")
    samples = (payload or {}).get("data", {}).get("result", [])
    return bool(samples) and float(samples[0]["value"][1]) < 15 and api(19093, "/api/v2/alerts") is not None


def wait_for(fn, seconds=30, *, stable=1, name=None):
    deadline = time.monotonic() + seconds
    count = 0
    while time.monotonic() < deadline:
        count = count + 1 if fn() else 0
        if count >= stable:
            return time.monotonic()
        time.sleep(INTERVAL)
    raise TimeoutError(f"Timed out waiting for {name or fn.__name__}")


class Traffic:
    def __init__(self):
        self.stop = threading.Event()
        self.samples = {"icmp": [], "http": []}
        self.threads = [threading.Thread(target=self.sample, args=(kind, fn), daemon=True)
                        for kind, fn in (("icmp", ping), ("http", http))]

    def sample(self, kind, fn):
        while not self.stop.is_set():
            at = time.monotonic()
            try:
                ok = fn()
            except (OSError, subprocess.SubprocessError):
                ok = False
            self.samples[kind].append((at, ok))
            self.stop.wait(max(0, INTERVAL - (time.monotonic() - at)))

    def __enter__(self):
        for thread in self.threads:
            thread.start()
        return self

    def __exit__(self, *_):
        self.stop.set()
        for thread in self.threads:
            thread.join()

    def summarize(self, begin, end):
        icmp = [ok for at, ok in self.samples["icmp"] if begin <= at <= end]
        http_samples = [(at, ok) for at, ok in self.samples["http"] if begin <= at <= end]
        failed = [at for at, ok in http_samples if not ok]
        if failed:
            next_ok = next((at for at, ok in http_samples if ok and at > failed[-1]), end)
            interruption = next_ok - failed[0]
        else:
            interruption = 0.0 if http_samples else None
        loss = 100 * icmp.count(False) / len(icmp) if icmp else None
        return loss, interruption, {"icmp_sent": len(icmp), "icmp_lost": icmp.count(False),
                                    "http_requests": len(http_samples)}


def recovery():
    result = run(sys.executable, "automation/python/recover.py", "--apply",
                 "--report-dir", str(ROOT / "evidence/incident-reports"), check=False)
    report_path = Path(result.stdout.strip())
    if not report_path.is_file():
        raise RuntimeError(f"Recovery did not generate a report: {result.stderr.strip()}")
    return json.loads(report_path.read_text()), report_path.relative_to(ROOT).as_posix()


def full_validation():
    verification = run("make", "connectivity", "compliance", check=False)
    if verification.returncode:
        raise RuntimeError(f"Post-rebuild smoke checks failed: {verification.stdout[-500:]} {verification.stderr[-500:]}")


def trial(test_id, number):
    wait_for(primary_service, 90, stable=2)
    rec = {"test_id": test_id, "scenario": SCENARIOS[test_id], "trial": number,
           "detection_s": None, "recovery_s": None, "convergence_s": None,
           "packet_loss_pct": None, "interruption_s": None, "success": False,
           "environment": ENV, "timestamp": datetime.now(timezone.utc).isoformat()}
    detail = {"test_id": test_id, "trial": number}
    begin = end = None
    traffic = Traffic()
    cleanup = []
    with traffic:
        time.sleep(1)
        baseline_end = time.monotonic()
        detail["baseline_packet_loss_pct"], _, _ = traffic.summarize(baseline_end - 1, baseline_end)
        try:
            if test_id == "FT-07":
                cleanup.append(lambda: vpn_link("hq1", 101, "up"))
                vpn_link("hq1", 101, "down")
                wait_for(lambda: route("vpn102") and http())
                time.sleep(1)
            begin = time.monotonic()

            def elapsed(at):
                return round(at - begin, 3)

            if test_id in {"FT-01", "FT-02"}:
                if test_id == "FT-01":
                    cleanup.append(lambda: vpn_link("hq1", 101, "up"))
                    vpn_link("hq1", 101, "down")
                else:
                    cleanup.append(lambda: compose("start", "hq1"))
                    compose("kill", "hq1")
                rec["detection_s"] = elapsed(wait_for(lambda: not route("vpn101")))
                rec["convergence_s"] = elapsed(wait_for(lambda: route("vpn102"), stable=2))
                rec["recovery_s"] = elapsed(wait_for(http, stable=2))
            elif test_id in {"FT-03", "FT-09"}:
                if test_id == "FT-09":
                    cleanup.append(lambda: compose("unpause", "azdns"))
                    compose("pause", "azdns")
                cleanup.append(lambda: compose("start", "hqdns"))
                compose("kill", "hqdns")
                rec["detection_s"] = elapsed(wait_for(lambda: not dns()))
                report, reference = recovery()
                detail["incident_report"] = reference
                if test_id == "FT-03":
                    assert report["status"] == "recovered", report["details"]
                    rec["recovery_s"] = elapsed(wait_for(dns, stable=2))
                else:
                    assert report["status"] == "escalated", report["details"]
                    assert report["rollback"] == "completed", "DNS rollback did not complete"
                    assert compose("ps", "--status", "exited", "--services", "hqdns").stdout.strip() == "hqdns"
                    detail["escalation_s"] = elapsed(time.monotonic())
            elif test_id in {"FT-04", "FT-05", "FT-06", "FT-08"}:
                name = {
                    "FT-04": "PhoenixHybridLatency", "FT-05": "PhoenixProductionUnavailable",
                    "FT-06": "PhoenixBothPathsUnavailable", "FT-08": "PhoenixTunnelMTUDrift",
                }[test_id]
                severity = "critical" if test_id == "FT-06" else "warning"
                assert not notified(name, severity), f"Pre-existing {name} alert"
                if test_id == "FT-04":
                    execute("hq1", "tc", "qdisc", "add", "dev", "vpn101", "root", "netem", "delay", "125ms")
                    cleanup.append(lambda: execute("hq1", "tc", "qdisc", "del", "dev", "vpn101", "root"))
                    detail["injected_delay_ms"] = 125
                elif test_id == "FT-05":
                    cleanup.append(lambda: compose("start", "prod"))
                    compose("kill", "prod")
                elif test_id == "FT-06":
                    for node, link in (("hq1", 101), ("hq2", 102)):
                        vpn_link(node, link, "down")
                        cleanup.append(lambda n=node, l=link: vpn_link(n, l, "up"))
                else:
                    execute("hq1", "ip", "link", "set", "vpn101", "mtu", "1300")
                    cleanup.append(lambda: execute("hq1", "ip", "link", "set", "vpn101", "mtu", "1400"))
                rec["detection_s"] = elapsed(wait_for(lambda: notified(name, severity), 45, name=name))
                detail.update(alertname=name, severity=severity)
                if test_id == "FT-04":
                    sample = api(19090, "/api/v1/query?query=phoenix_latency_ms")
                    detail["alert_rtt_ms"] = float(sample["data"]["result"][0]["value"][1])
                if test_id in {"FT-05", "FT-06"}:
                    assert not http(), "Alert fired for a still healthy service"
                while cleanup:
                    cleanup.pop()()
                if test_id == "FT-06":
                    rec["convergence_s"] = elapsed(wait_for(lambda: route("vpn101"), stable=2))
                rec["recovery_s"] = elapsed(wait_for(lambda: not notified(name, severity) and http(), 45, stable=2))
            elif test_id == "FT-07":
                vpn_link("hq1", 101, "up")
                rec["convergence_s"] = elapsed(wait_for(lambda: route("vpn101") and http(), stable=3))
                rec["recovery_s"] = rec["convergence_s"]
            elif test_id == "FT-10":
                cleanup.append(lambda: run("make", "lab-up", timeout=60))
                run("make", "lab-down", timeout=60)
                rec["detection_s"] = elapsed(wait_for(lambda: not http()))
                up_at = time.monotonic()
                run("make", "lab-up", timeout=60)
                wait_for(primary_service, 90, stable=2)
                full_validation()
                detail["provisioning_s"] = round(time.monotonic() - up_at, 3)
                rec["recovery_s"] = elapsed(time.monotonic())
                cleanup.clear()
            time.sleep(1)
            rec["success"] = True
        except (AssertionError, RuntimeError, TimeoutError, subprocess.SubprocessError, ValueError, OSError) as error:
            detail["error"] = f"{type(error).__name__}: {error}"
            if isinstance(error, subprocess.CalledProcessError):
                detail["command_stderr"] = error.stderr.strip()
        finally:
            end = time.monotonic()
            for undo in reversed(cleanup):
                undo()
    loss, interruption, counts = traffic.summarize(begin, end) if begin is not None else (None, None, {})
    rec["packet_loss_pct"] = None if loss is None else round(loss, 3)
    rec["interruption_s"] = None if interruption is None else round(interruption, 3)
    detail.update(counts)
    return rec, detail


def save(out, rows, details):
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(rows, indent=2) + "\n")
    with (out / "results.csv").open("w", newline="") as stream:
        csv_out = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        csv_out.writeheader()
        csv_out.writerows(rows)
    (out / "trial-details.json").write_text(json.dumps(details, indent=2) + "\n")
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["test_id"]].append(row)
    summary = {}
    for key, group in grouped.items():
        entry = {"trials": len(group), "successful_trials_pct": round(100 * mean(r["success"] for r in group), 3)}
        for metric in ("detection_s", "recovery_s", "convergence_s", "packet_loss_pct", "interruption_s"):
            valid = [r[metric] for r in group if r[metric] is not None]
            entry["mean_" + metric] = round(mean(valid), 3) if valid else None
        summary[key] = entry
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--confirm-local-faults", action="store_true", required=True)
    parser.add_argument("--test", action="append", choices=tuple(SCENARIOS))
    parser.add_argument("--primary-trials", type=int, default=5, choices=range(1, 21))
    parser.add_argument("--out", type=Path, default=ROOT / "evidence/benchmarks")
    args = parser.parse_args()
    if platform.system() not in {"Linux", "Darwin"}:
        parser.error("requires the isolated Docker lab on Linux or Docker Desktop")
    wait_for(monitoring_ready, name="fresh local collector data in Prometheus and a reachable Alertmanager")
    rows, details = [], []
    for test_id in args.test or SCENARIOS:
        for number in range(1, (args.primary_trials if test_id == "FT-01" else 1) + 1):
            row, detail = trial(test_id, number)
            rows.append(row)
            details.append(detail)
            save(args.out, rows, details)
            print(f"{test_id} trial {number}: {'PASS' if row['success'] else 'FAIL'} "
                  f"detect={row['detection_s']} recover={row['recovery_s']} "
                  f"converge={row['convergence_s']} loss={row['packet_loss_pct']}% "
                  f"interruption={row['interruption_s']} {detail.get('error', '')}", flush=True)
    return int(not all(row["success"] for row in rows))


if __name__ == "__main__":
    raise SystemExit(main())
