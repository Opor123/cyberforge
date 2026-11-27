---
id: net-tcp
title: TCP handshakes and ports
section: fundamentals
difficulty: intermediate
duration: 35
prerequisites: [net-ipv4]
objectives:
  - Describe the TCP three-way handshake
  - Explain how a port scanner tells an open port from a closed one
  - Build a minimal TCP connect scanner in Python against your own machine
skills: {net.tcp: 1.0, net.models: 0.3}
quiz:
  - id: q1
    q: What is the correct order of the TCP three-way handshake?
    options: ["SYN, ACK, SYN-ACK", "SYN, SYN-ACK, ACK", "ACK, SYN, SYN-ACK", "SYN-ACK, SYN, ACK"]
    answer: 1
    explain: The client sends SYN, the server answers SYN-ACK, and the client confirms with ACK. Then data can flow.
  - id: q2
    q: You send a SYN to a port and get back a RST. What does that usually mean?
    options: [The port is open, The port is closed, A firewall silently dropped it, The host is offline]
    answer: 1
    explain: A reset means the host is up but nothing is listening on that port. A silent drop (no reply at all) usually points to a firewall.
  - id: q3
    q: Why does a "connect" scan show up more clearly in the target's logs than a SYN scan?
    options: [It sends more packets per second, It completes the handshake so the application sees a connection, It uses UDP instead of TCP, It spoofs the source address]
    answer: 1
    explain: A connect scan finishes the handshake, so the listening program gets a real connection it can log. A SYN scan sends a reset before the handshake completes.
---
## Introduction
IP gets a packet to the right host. **TCP** gets the bytes to the right program on
that host, in order, without loss. The program is identified by a **port** number
(0–65535): web servers usually listen on 443, SSH on 22.

## Core theory: the handshake
Before any data, the two sides agree to talk:

```
client                server
  | ---- SYN ----------> |   "I'd like to connect"
  | <--- SYN-ACK ------- |   "OK, I'm listening"
  | ---- ACK ----------> |   "Great, starting"
```

If nothing is listening on the port, the server's operating system answers the SYN
with **RST** (reset) instead.

## How it breaks: port scanning
That difference is all a port scanner needs:

| Reply to SYN | Meaning |
|---|---|
| SYN-ACK | open: a service is listening |
| RST | closed: host is up, nothing listening |
| nothing | filtered: probably a firewall dropping it |

A **connect scan** completes the handshake using the operating system's normal
socket call. A **SYN scan** sends only the SYN, reads the answer, and resets. It
needs raw sockets (administrator rights), and the target application never sees a
full connection.

## Build a mini version
A connect scanner in a few lines. Run it **only against your own machine**:

```python
import socket

def scan(host: str, ports: range, timeout: float = 0.3) -> list[int]:
    open_ports = []
    for port in ports:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            if s.connect_ex((host, port)) == 0:   # 0 means the handshake completed
                open_ports.append(port)
    return open_ports

print(scan("127.0.0.1", range(8590, 8610)))
```

Expected output while CyberForge runs on port 8600: `[8600]`. `connect_ex` returns
an error code instead of raising, so closed ports are just a non-zero number.

**Common errors:** a very short timeout can miss slow hosts; scanning thousands of
ports one by one is slow. Real tools send probes in parallel.

## Security implications and fixes
- Every open port is attack surface. **Fix:** run only the services you need, bind
  internal ones to `127.0.0.1`, and filter the rest with a host firewall.
- Scans are noisy in logs and IDS alerts. **Defence:** detecting many connection
  attempts from one source across many ports is a classic alert rule.

## Practise legally
Scan only systems you own or are explicitly authorised to test, for example your
own lab VMs, or the targets provided by TryHackMe and Hack The Box.

## Summary
SYN, SYN-ACK, ACK opens a connection; RST means closed; silence usually means
filtered. A scanner is just that logic in a loop.

## Further reading
- RFC 9293, *Transmission Control Protocol (TCP)* (2022)
- Nmap reference guide, "Port Scanning Techniques": https://nmap.org/book/man-port-scanning-techniques.html
