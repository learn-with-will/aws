---
slug: elastic-load-balancing
title: "Elastic Load Balancing"
topic: load-balancing-and-auto-scaling
kind: concept
summary: "One address in front of many servers: why the café needs a load balancer, the types AWS offers, and how listeners, target groups and health checks fit."
goal: "Explain what a load balancer does, choose between Application, Network and Gateway Load Balancers, and describe listeners, target groups and health checks."
requires: [ec2-instances, availability-zones]
tags: [elb, load-balancing, alb, nlb, health-checks, availability-zones]
related: [application-load-balancers, auto-scaling-groups, availability-zones, high-availability]
---
## Why you need it

> **Key idea:** a **load balancer** gives customers **one address** and spreads their requests over **several healthy servers**.

At noon, the café's ordering page gets more requests than at any other time of day. Lesson 6.2's
single instance has two problems then. It may be too small for the rush, and if it fails, or its
Availability Zone has a bad day (lesson 3.2), the café takes no orders at all.

The fix is more than one server, in more than one zone. But customers can't be expected to pick a
server's IP address, and those addresses change whenever a server is replaced. A **load balancer**
sits in front: customers send every request to it, and it forwards each one to a server that's
working. AWS's service for this is **Elastic Load Balancing (ELB)**.

## What a load balancer does

> **Key idea:** it **routes** each request to a **healthy** target and **scales itself** with the traffic.

AWS's documentation sums ELB up in three jobs:

- **Distribute** incoming traffic across multiple **targets**: EC2 instances, containers, IP
  addresses or Lambda functions, in one or more Availability Zones.
- **Monitor** the health of its targets and send traffic only to healthy ones.
- **Scale** itself as traffic changes, without you sizing it.

Here's one request on its way through:

```sequence
@steps
actor c: Customer | browser @neutral
actor lb: Load balancer | cafe-alb @primary
actor t: Instance | cafe-api, eu-west-1b @blue
c -> lb: GET /menu
note lb: pick a healthy target
lb -> t: GET /menu
t -> lb: 200 menu JSON
lb -> c: 200 menu JSON
```

The customer never learns which instance answered. You can add, remove or replace instances behind
the load balancer without changing the address customers use.

## The load balancer types

> **Key idea:** **Application** for HTTP, **Network** for raw TCP and UDP, **Gateway** for network appliances.

ELB offers several types. Pick by what kind of traffic you're balancing:

| Type | Works at | Good for |
|---|---|---|
| **Application Load Balancer** (ALB) | HTTP and HTTPS (layer 7) | Web apps and APIs, routing by path or host |
| **Network Load Balancer** (NLB) | TCP, UDP and TLS (layer 4) | Very high traffic, non-HTTP protocols, fixed IP addresses |
| **Gateway Load Balancer** | Network packets | Running firewalls and other virtual appliances |

An ALB reads each HTTP request, so its **rules** can send `/menu` to one set of servers and
`/orders` to another, redirect HTTP to HTTPS, or answer with a fixed response. An NLB doesn't look
inside requests; it passes connections through and can handle millions of requests per second.
It gets a static IP address in each zone, and you can attach your own Elastic IP addresses.

Two more names you may meet. The **Classic Load Balancer** is the previous generation; AWS
recommends migrating off it. **ELB for Envoy** runs the open-source Envoy proxy as a managed
service, for teams that need its features; AWS says ALB and NLB fit most needs. The café's API
speaks HTTP, so it uses an ALB.

## Listeners, rules and target groups

> **Key idea:** a **listener** accepts connections, its **rules** pick a **target group**, the target group holds the servers.

An ALB is built from three parts:

- A **listener** checks for connections on a protocol and port, such as HTTP on port 80. Each
  listener has a **default rule** and optionally more rules, checked in priority order.
- A **rule** has conditions (path, host, header, method and more) and an action, usually "forward
  to this target group".
- A **target group** is a set of registered targets, with the protocol and port to reach them and
  the **health check** to run against them. A target can belong to several target groups.

```flow
l: Listener | HTTP :80 @primary
r: Default rule | forward @neutral
tg: Target group | cafe-api-tg @blue
a: Instance | eu-west-1a @green
b: Instance | eu-west-1b @green
l -> r
r -> tg
tg -> a
tg -> b
```

## Health checks

> **Key idea:** the load balancer **asks each target** regularly and stops sending traffic to those that fail.

Each target group sends a request to every target at a fixed interval, to a **health check path**
you choose. A target that answers with the expected status code enough times in a row is
**healthy**; one that fails enough times is **unhealthy** and gets no new requests. For an ALB the
defaults are: path `/`, every 30 seconds, a 5-second timeout, 5 successes to become healthy,
2 failures to become unhealthy, and success code 200.

The café API will get its own `/health` path in lesson 7.2, so the check tests the app itself, not
just whether the server is switched on.

> **You might think:** "If every target is unhealthy, the load balancer sends nothing."
>
> **Actually:** if all targets in a target group fail at once, an ALB **fails open**: it sends
> requests to all of them anyway, in case the health check itself is wrong. Lesson 7.4 shows what
> customers see then.

## Zones and addresses

> **Key idea:** an ALB runs a **node in each zone** you enable, needs **at least two**, and is reached by **DNS name**.

When you enable an Availability Zone for a load balancer, ELB creates a **load balancer node** in
it. An ALB requires at least two zones, so it keeps working if one fails. With an ALB, each node
spreads requests over targets in **all** enabled zones (**cross-zone load balancing** is always on
at the load balancer level).

You reach a load balancer through its **DNS name**, never a fixed IP address, because ELB changes
the addresses behind the name as it scales. An ALB's name looks like this:

```text
cafe-alb-1234567890.eu-west-1.elb.amazonaws.com
```

Lesson 20.1 points the café's own domain at it.

An **internet-facing** load balancer has public addresses; an **internal** one can only be reached
from inside the network. A load balancer is charged for every hour it exists plus for the traffic
it handles, so delete test ones when you're done.

## Common mistakes

- **One zone.** An ALB needs two, and the targets should be spread over them too.
- **Health checks on `/` only.** A static page can answer while the app behind it is broken.
- **Hard-coding a load balancer's IP address.** Use its DNS name.
- **An NLB for a web app** that needs path-based rules, or an ALB for a non-HTTP protocol.

## Recap

- A load balancer gives customers one address and sends each request to a healthy target.
- ALB for HTTP and HTTPS, NLB for TCP and UDP at high volume, Gateway Load Balancer for appliances.
- A listener's rules forward requests to target groups; target groups hold targets and health checks.
- Unhealthy targets get no traffic, unless all are unhealthy and the ALB fails open.
- An ALB has a node in at least two zones and is reached by its DNS name.

**You now know what a load balancer does and which one the café needs.** Next, lesson 7.2 builds an
Application Load Balancer in front of two café instances.
