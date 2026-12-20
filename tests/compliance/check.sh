#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
run() { docker compose -f lab/compose.yaml exec -T "$@"; }
probe() {
  run "$1" curl --noproxy '*' -fsS --connect-timeout 1 --max-time 2 "http://$2/" >/dev/null
}
allow() { probe "$1" "$2" && echo "PASS allow $1 -> $2"; }
deny() {
  if probe "$1" "$2" 2>/dev/null; then
    echo "FAIL: access from $1 to $2 unexpectedly permitted" >&2
    exit 1
  else
    status=$?
    case "$status" in
      7|28) echo "PASS deny $1 -> $2" ;;
      *) echo "FAIL: probe malfunction (curl status $status)" >&2; exit 1 ;;
    esac
  fi
}

allow employee 10.30.10.10:8080
allow developer 10.40.10.10:8080
allow prod 10.30.10.11:5432
deny dev 10.30.10.11:5432
deny guest 10.30.10.10:8080
allow manager 10.50.10.10:9090
deny employee 10.50.10.10:9090
deny public 10.30.10.11:5432
allow shared 10.30.10.10:8080
run azhub nft list chain inet phoenix forward | grep -E 'counter packets [1-9][0-9]* bytes [1-9][0-9]* drop'
echo "PASS: approved connectivity matrix and firewall drop counters"
