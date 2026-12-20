#!/bin/sh
set -eu
cd /etc/phoenix/routers
node=$1
daemons="zebra bgpd"
case "$node" in
  hq1|hq2)
    ip addr flush dev trunk scope global
    if [ "$node" = hq1 ]; then
      host=2; ospf=1; branch=5; priority=150
      tunnel_ip=10.250.0.1; peer=10.250.250.13; local_ip=10.250.250.11; xfrm=101
    else
      host=3; ospf=2; branch=9; priority=100
      tunnel_ip=10.250.0.5; peer=10.250.250.13; local_ip=10.250.250.12; xfrm=102
    fi
    : > /etc/frr/phoenix-vrrp.conf
    for vid in 10 20 30 40 80; do
      case "$vid" in
        80) prefix=10.80.10 ;;
        *) prefix=10.10.$vid ;;
      esac
      ip link add link trunk name "vlan$vid" type vlan id "$vid"
      ip addr add "$prefix.$host/24" dev "vlan$vid"
      ip link set "vlan$vid" up
      mac=$(printf '00:00:5e:00:01:%02x' "$vid")
      ip link add link "vlan$vid" name "vrrp$vid" address "$mac" type macvlan mode bridge
      ip addr add "$prefix.1/24" dev "vrrp$vid"
      ip link set "vrrp$vid" up
      printf 'interface vlan%s\n vrrp %s version 3\n vrrp %s priority %s\n vrrp %s advertisement-interval 500\n vrrp %s ip %s.1\n!\n' \
        "$vid" "$vid" "$vid" "$priority" "$vid" "$vid" "$prefix" >> /etc/frr/phoenix-vrrp.conf
    done
    ip link add link trunk name core type vlan id 250
    ip addr add "10.250.1.$ospf/30" dev core
    ip link set core up
    ip addr add "10.250.1.$branch/30" dev wan
    ip addr add "10.250.2.$ospf/32" dev lo
    daemons="$daemons ospfd vrrpd"
    sh ../vpn/setup.sh "$local_ip" "$peer" "$xfrm" "$tunnel_ip" trap
    ;;
  azhub)
    sh ../vpn/setup.sh 10.250.250.13 10.250.250.11 101 10.250.0.2 none \
      10.250.250.13 10.250.250.12 102 10.250.0.6 none
    ;;
  fra)
    ip addr add 10.250.1.6/30 dev wan
    ip addr add 10.250.1.10/30 dev wan
    ;;
  *) exit 2 ;;
esac
nft -f ../firewall/policy.nft
case "$node" in
  hq1|hq2) nft -f ../firewall/hq-asymmetric.nft ;;
esac

mkdir -p /run/frr
chown frr:frr /run/frr
printf 'log stdout informational\n' > /etc/frr/frr.conf
for daemon in $daemons; do
  if [ "$daemon" = vrrpd ]; then
    /usr/lib/frr/vrrpd -d -f /etc/frr/phoenix-vrrp.conf
  else
    /usr/lib/frr/"$daemon" -d
  fi
done
vtysh -f "$node.conf"
for daemon in $daemons; do
  test -s "/run/frr/$daemon.pid"
done
trap 'exit 0' TERM INT
while :; do
  for daemon in $daemons; do
    kill -0 "$(cat "/run/frr/$daemon.pid")"
  done
  if [ "$node" != fra ]; then
    kill -0 "$(cat /run/charon.pid)"
  fi
  sleep 2 &
  wait "$!"
done
