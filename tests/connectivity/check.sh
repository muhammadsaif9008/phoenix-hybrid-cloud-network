#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
run() { docker compose -f lab/compose.yaml exec -T "$@"; }

run hq1 vtysh -c 'show ip ospf neighbor' | grep -E '10\.250\.2\.2 +.*Full'
test "$(run hq1 vtysh -c 'show vrrp' | grep -c 'Status (v4).*Master')" = 5
test "$(run hq2 vtysh -c 'show vrrp' | grep -c 'Status (v4).*Backup')" = 5
run azhub swanctl --list-sas | grep -E 'vpn10[12]:.*ESTABLISHED'
test "$(run azhub vtysh -c 'show ip bgp summary json' | python3 -c 'import json,sys; peers=json.load(sys.stdin)["ipv4Unicast"]["peers"]; print(sum(p["state"] == "Established" for p in peers.values()))')" = 2
test "$(run azhub swanctl --list-sas | grep -Ec 'vpn10[12]:.*ESTABLISHED')" = 2
test "$(run employee dig +short +time=1 +tries=1 @10.10.20.53 app.prod.cloud.test A)" = 10.30.10.10
test "$(run employee dig +short +time=1 +tries=1 @10.10.20.53 monitoring.shared.test A)" = 10.50.10.10
test "$(run prod dig +short +time=1 +tries=1 @10.20.3.4 files.office.test A)" = 10.10.20.53
run branch curl --noproxy '*' -fsS --max-time 3 http://10.30.10.10:8080/
run employee curl --noproxy '*' -fsS --max-time 3 http://10.30.10.10:8080/
echo "PASS: OSPF, VRRP, dual IKE/BGP, bidirectional DNS and Budapest/Frankfurt connectivity"
