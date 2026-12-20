# Local forwarding model

HQ clients use their VLAN's VRRP address. The two HQ routers form an OSPF
adjacency on VLAN 250 and peer over loopbacks. Frankfurt is dual-homed with
explicit eBGP filters. The emulated Azure hub peers over each IPsec XFRM
interface and distributes production, development, shared and resolver
prefixes. Both directions prefer the primary VPN using local preference.
Cloud routes learned over iBGP never leak back into Azure. The HQ guest
prefix is not advertised.

On a primary VPN fault, the primary router can remain the active LAN gateway
and forward through the other HQ router via OSPF. The return traffic can reach
the client directly via the backup router. The Azure boundary stays stateful;
HQ applies explicit tuple-scoped request/reply rules before conntrack so local
asymmetry does not block a permitted service. Unapproved forwarded traffic
is still denied. On complete HQ router loss, VRRP moves the virtual MAC and
gateway to the other router. Use Docker namespaces only; do not connect these
test networks to real workloads.

The `database` listener is an HTTP test double on TCP/5432, not a real database.
The `public` container is an isolated untrusted-zone endpoint, not the Internet.
The two DNS containers are authoritative for their own test zones and forward
the other party's zones only. A healthy resolver outside the lab is not assumed.
