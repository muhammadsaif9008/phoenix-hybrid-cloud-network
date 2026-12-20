#!/bin/sh
set -eu
case "$1" in
  vlan)
    ip addr flush dev trunk scope global
    ip link add link trunk name "vlan$2" type vlan id "$2"
    ip addr add "$3/24" dev "vlan$2"
    ip link set "vlan$2" up
    ip route replace default via "$4"
    shift 4
    ;;
  lan)
    ip route replace default via "$3" dev "$2"
    shift 3
    ;;
  *) exit 2 ;;
esac
mkdir -p /www
printf 'Project Phoenix service ready\n' > /www/index.html
if [ "$#" -gt 0 ]; then
  exec "$@"
fi
exec sleep infinity
