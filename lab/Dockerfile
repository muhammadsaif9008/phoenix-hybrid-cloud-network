FROM coredns/coredns:1.12.4 AS dns
FROM alpine:3.22.2 AS endpoint
RUN apk add --no-cache bind-tools busybox-extras curl iproute2 iputils
COPY --from=dns /coredns /usr/local/bin/coredns
COPY topology/endpoint.sh /usr/local/bin/endpoint
ENTRYPOINT ["/bin/sh", "/usr/local/bin/endpoint"]

FROM alpine:3.22.2 AS router
RUN apk add --no-cache frr iproute2 iputils nftables strongswan
COPY routers /etc/phoenix/routers
COPY vpn /etc/phoenix/vpn
COPY firewall /etc/phoenix/firewall
ENTRYPOINT ["/bin/sh", "/etc/phoenix/routers/start.sh"]
