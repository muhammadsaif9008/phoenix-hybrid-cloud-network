#!/usr/bin/env python3
"""Refuse to start when host or foreign Docker networks overlap Phoenix."""
import ipaddress
import json
import subprocess
import sys

RESERVED = tuple(
    ipaddress.ip_network(f"10.{second}.0.0/16")
    for second in (10, 20, 30, 40, 50, 60, 70, 80, 250)
)


def command(*args):
    return subprocess.check_output(args, text=True)


def overlaps(cidr):
    net = ipaddress.ip_network(cidr, strict=False)
    return net.version == 4 and any(net.overlaps(reserved) for reserved in RESERVED)


def main():
    ids = command("docker", "network", "ls", "-q").split()
    own_bridges = set()
    conflicts = []
    for network in json.loads(command("docker", "network", "inspect", *ids)) if ids else []:
        if network["Labels"].get("com.docker.compose.project") == "phoenix":
            own_bridges.add(network["Options"].get(
                "com.docker.network.bridge.name", f"br-{network['Id'][:12]}"
            ))
            continue
        for config in network["IPAM"]["Config"] or []:
            if config.get("Subnet") and overlaps(config["Subnet"]):
                conflicts.append(f"Docker network {network['Name']}: {config['Subnet']}")
    if sys.platform.startswith("linux"):
        for route in json.loads(command("ip", "-j", "-4", "route", "show", "table", "all")):
            if route.get("dst", "default") not in {"default", "0.0.0.0/0"} and route.get("dev") not in own_bridges:
                if overlaps(route["dst"]):
                    conflicts.append(f"Linux route: {route['dst']} via {route.get('dev', route.get('gateway', '?'))}")
    elif sys.platform == "darwin":
        for line in command("netstat", "-rn", "-f", "inet").splitlines():
            fields = line.split()
            if not fields or not fields[0][0].isdigit():
                continue
            dest, _, prefix = fields[0].partition("/")
            parts = dest.split(".")
            cidr = f"{'.'.join(parts + ['0'] * (4 - len(parts)))}/{prefix or len(parts) * 8}"
            if cidr != "0.0.0.0/0" and overlaps(cidr):
                conflicts.append(f"macOS route: {fields[0]}")
    else:
        sys.exit("Check host routes against lab/topology/design-constants.yaml before using this host.")
    if conflicts:
        sys.exit("\n".join(conflicts))
    print("No overlapping IPv4 routes or foreign Docker network allocations found.")


if __name__ == "__main__":
    main()
