"""Host-side, read-only Docker probes; publishes an atomic Prometheus snapshot."""
import argparse
import json
import re
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPOSE = ("docker", "compose", "-f", str(ROOT / "lab/compose.yaml"))
OUTPUT = ROOT / "lab/.local/telemetry/metrics.txt"
PEERS = {
    "azhub": {"10.250.0.1", "10.250.0.5"},
    "hq1": {"10.250.0.2", "10.250.1.6", "10.250.2.2"},
    "hq2": {"10.250.0.6", "10.250.1.10", "10.250.2.1"},
    "fra": {"10.250.1.5", "10.250.1.9"},
}


def run(*args):
    try:
        result = subprocess.run(args, text=True, capture_output=True, timeout=5)
        return result.stdout if result.returncode == 0 else ""
    except subprocess.TimeoutExpired:
        return ""


def execute(service, *args):
    return run(*COMPOSE, "exec", "-T", service, *args)


def parse_json(data, fallback):
    try:
        parsed = json.loads(data)
    except ValueError:
        return fallback
    return parsed if isinstance(parsed, type(fallback)) else fallback


def router_metrics(router):
    bgp = execute(router, "vtysh", "-c", "show bgp summary json")
    summary = parse_json(bgp, {})
    peers = summary.get("ipv4Unicast", {}).get("peers", {})
    yield f'phoenix_router_up{{router="{router}"}} {int(bool(summary))}'
    for peer in sorted(PEERS[router]):
        established = peers.get(peer, {}).get("state") == "Established"
        yield f'phoenix_bgp_peer_up{{router="{router}",peer="{peer}"}} {int(established)}'
    interfaces = execute(router, "ip", "-s", "-j", "link")
    for link in parse_json(interfaces, []):
        name = link["ifname"]
        if name in {"wan", "vpn101", "vpn102", "core", "trunk"}:
            for direction in ("rx", "tx"):
                data = link.get("stats64", link.get("stats", {})).get(direction, {})
                if "bytes" in data:
                    yield f'phoenix_interface_bytes_total{{router="{router}",link="{name}",direction="{direction}"}} {data["bytes"]}'
        if router == "hq1" and name == "vpn101":
            yield f'phoenix_primary_mtu {link["mtu"]}'


def vpn_metrics():
    sas = execute("azhub", "swanctl", "--list-sas")
    for vpn in ("vpn101", "vpn102"):
        installed = re.search(rf"(?m)^\s+{vpn}:.*INSTALLED", sas) is not None
        yield f'phoenix_vpn_up{{tunnel="{vpn}"}} {int(installed)}'


def ping_metrics():
    out = execute("employee", "ping", "-c", "3", "-i", "0.2", "-W", "1", "10.30.10.10")
    loss = re.search(r"([0-9.]+)% packet loss", out)
    if loss:
        yield f"phoenix_packet_loss_pct {loss[1]}"
    rtt = re.search(r" = [0-9.]+/([0-9.]+)/[0-9.]+/", out)
    if rtt:
        yield f"phoenix_latency_ms {rtt[1]}"


def http_metrics():
    body = execute("employee", "curl", "--noproxy", "*", "-fsS", "--max-time", "1", "http://10.30.10.10:8080/")
    yield f"phoenix_application_up {int(body.strip() == 'Project Phoenix service ready')}"


def dns_metrics():
    out = execute("employee", "dig", "+short", "+tries=1", "+time=1", "@10.10.20.53",
                  "app.prod.cloud.test", "A")
    yield f"phoenix_dns_up {int(out.strip() == '10.30.10.10')}"


def resource_metrics():
    stats = run("docker", "stats", "--no-stream", "--format", "{{json .}}",
                *(f"phoenix-{router}-1" for router in PEERS))
    for line in stats.splitlines():
        row = parse_json(line, {})
        if not row:
            continue
        router = row["Name"].removeprefix("phoenix-").removesuffix("-1")
        for field, metric in (("CPUPerc", "cpu_percent"), ("MemPerc", "memory_percent")):
            value = row[field].rstrip("%")
            if value and value != "--":
                yield f'phoenix_{metric}{{router="{router}"}} {float(value)}'


def recovery_metrics():
    counts = {status: 0 for status in ("recovered", "escalated", "dry_run", "manual")}
    for path in (ROOT / "evidence/incident-reports").glob("*.json"):
        try:
            status = json.loads(path.read_text()).get("status")
        except (OSError, ValueError):
            continue
        if status in counts:
            counts[status] += 1
    for status, count in counts.items():
        yield f'phoenix_recovery_reports{{status="{status}"}} {count}'


def collect():
    with ThreadPoolExecutor(max_workers=10) as workers:
        snapshots = [workers.submit(lambda node: tuple(router_metrics(node)), router) for router in PEERS]
        for probe in (vpn_metrics, ping_metrics, http_metrics, dns_metrics, resource_metrics, recovery_metrics):
            snapshots.append(workers.submit(lambda query: tuple(query()), probe))
        values = [item for snapshot in snapshots for item in snapshot.result()]
    values.append(f"phoenix_collected_timestamp_seconds {time.time()}")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=OUTPUT.parent, delete=False) as staging:
        staging.write("\n".join(values) + "\n")
    pending = Path(staging.name)
    pending.chmod(0o644)
    pending.replace(OUTPUT)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()
    while True:
        collect()
        if args.once:
            return
        time.sleep(1)


if __name__ == "__main__":
    main()
