---
id: net-layers
title: How networks are layered
section: fundamentals
difficulty: beginner
duration: 20
objectives:
  - Name the four TCP/IP layers and what each one is responsible for
  - Map common protocols (Ethernet, IP, TCP, HTTP) to their layer
  - Explain encapsulation and why an attacker cares which layer they're on
skills: {net.models: 1.0}
next: net-ipv4
quiz:
  - id: q1
    q: Which layer is responsible for getting a packet from one network to another?
    options: [Link, Internet, Transport, Application]
    answer: 1
    explain: The Internet layer (IP) handles addressing and routing between networks. The link layer only moves frames across one local network.
  - id: q2
    q: When your browser sends an HTTP request, what wraps the HTTP data directly?
    options: [An Ethernet frame, An IP packet, A TCP segment, Nothing, HTTP is sent raw]
    answer: 2
    explain: HTTP sits on top of TCP, so the HTTP bytes become the payload of a TCP segment, which is then put inside an IP packet, which goes inside a link-layer frame.
  - id: q3
    q: A switch forwards traffic based on MAC addresses. Which layer is it working at?
    options: [Link, Internet, Transport, Application]
    answer: 0
    explain: MAC addresses belong to the link layer. Routers work with IP addresses at the Internet layer.
---
## Introduction
Every message that crosses a network is handled by several independent pieces of
software, each solving one problem. Splitting the job into **layers** means a web
browser doesn't need to know whether it's on Wi-Fi or a cable, and a network card
doesn't need to know what a web page is.

## Core theory
The TCP/IP model has four layers. Each one only talks to the layer directly above
and below it.

| Layer | Job | Examples |
|---|---|---|
| Application | What the program wants to say | HTTP, DNS, SSH |
| Transport | Which program on the host, reliably or not | TCP, UDP |
| Internet | Which host, across networks | IPv4, IPv6, ICMP |
| Link | Which device on this local network | Ethernet, Wi-Fi |

You'll also meet the seven-layer **OSI model**. It's a teaching reference more than
a real protocol stack, but people use its numbers as shorthand: "a layer 2 attack"
means the link layer, "layer 7" means the application.

## Encapsulation
Going down the stack, each layer wraps the data from above in its own header:

```
[ Ethernet hdr | IP hdr | TCP hdr | HTTP request ... ]
   link          internet  transport  application
```

The receiver unwraps in reverse. Each header holds only what that layer needs:
MAC addresses in Ethernet, IP addresses in IP, port numbers in TCP.

## Common misconceptions
- **"The OSI model is how the internet works."** Real traffic uses TCP/IP. OSI is vocabulary.
- **"Higher layers are more secure."** Each layer has its own weaknesses; encryption at one layer (TLS) doesn't hide the headers of the layers below it.

## Security implications
Knowing the layer tells you what an attacker can see and change:

- On the **link** layer, someone on your local network can spoof MAC addresses or poison ARP tables to sit in the middle of traffic.
- On the **Internet** layer, source IP addresses can be forged in packets that don't need a reply.
- On the **transport** layer, open ports reveal which services a host runs.
- On the **application** layer, the bugs are in the program itself: injection, broken authentication.

Defences work the same way: switch port security for layer 2, filtering at
routers for layer 3, firewalls for ports, secure code for the application.

## Summary
Four layers, each with one job, each wrapping the one above. When you analyse an
attack or a defence, first ask which layer it lives on.

## Further reading
- RFC 1122, *Requirements for Internet Hosts — Communication Layers* (1989): the original description of the TCP/IP layers.
