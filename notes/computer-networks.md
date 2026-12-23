# Computer Networks

## TCP and UDP
TCP is a connection-based protocol that delivers data reliably and in order. UDP is a connectionless protocol that sends datagrams without guaranteeing delivery. Video calls and games often choose UDP because a late packet is worse than a lost one.

## TCP handshake
A TCP connection opens with three messages: SYN, SYN-ACK and ACK. The three-way handshake lets both sides agree on starting sequence numbers before data is sent.

## DNS
DNS is a distributed directory that translates domain names into IP addresses. A resolver asks a root server, then the top-level domain server, then the authoritative server, and caches the result for its time to live.

## HTTP and HTTPS
HTTP is a stateless request and response protocol used by the web. HTTPS is HTTP carried over TLS, which encrypts traffic and proves the identity of the server with a certificate. Status codes in the 400s report a client mistake and codes in the 500s report a server failure.

## Addressing
An IP address is a number that identifies a device on a network. A subnet mask is a pattern that separates the network part of an address from the host part. NAT is a method that lets many private devices share one public address.
