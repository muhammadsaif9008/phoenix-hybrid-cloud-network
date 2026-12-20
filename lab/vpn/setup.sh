#!/bin/sh
set -eu
umask 077
mkdir -p /run/phoenix-swanctl
conf=/run/phoenix-swanctl/swanctl.conf
psk=$(cat /run/secrets/vpn_psk)
case "$psk" in
  ''|*[!0-9a-f]*) exit 2 ;;
esac
[ "${#psk}" -eq 64 ]
printf 'connections {\n' > "$conf"
while [ "$#" -gt 0 ]; do
  local_addr=$1; peer=$2; id=$3; tunnel=$4; start=$5
  shift 5
  ip link add "vpn$id" type xfrm dev wan if_id "$id"
  ip link set "vpn$id" mtu 1400 up
  ip addr add "$tunnel/30" dev "vpn$id"
  printf '%s\n' "
  vpn$id {
    version = 2
    local_addrs = $local_addr
    remote_addrs = $peer
    proposals = aes256gcm16-prfsha256-modp2048
    mobike = no
    dpd_delay = 3s
    local {
      auth = psk
      id = $local_addr
    }
    remote {
      auth = psk
      id = $peer
    }
    children {
      vpn$id {
        local_ts = 0.0.0.0/0
        remote_ts = 0.0.0.0/0
        esp_proposals = aes256gcm16-modp2048
        if_id_in = $id
        if_id_out = $id
        start_action = $start
      }
    }
  }" >> "$conf"
done
printf '}\nsecrets {\n  ike-lab {\n    secret = %s\n  }\n}\n' "$psk" >> "$conf"
unset psk
sed -i 's/^    load = yes/    load = no/' /etc/strongswan.d/charon/bypass-lan.conf
/usr/lib/strongswan/charon &
i=0
while [ ! -S /run/charon.vici ]; do
  [ "$i" -lt 30 ] || exit 1
  sleep 0.2
  i=$((i + 1))
done
swanctl --load-all --file "$conf" --noprompt
rm -f "$conf"
