---
slug: elastic-load-balancing
title: "Application and Network Load Balancers"
topic: scaling-and-resilience
kind: concept
summary: "Distribute traffic across targets using Application Load Balancers (ALB) and Network Load Balancers (NLB)."
tags: ['elb', 'alb', 'nlb', 'load-balancing']
related: ['target-groups-and-health-checks', 'auto-scaling-groups', 'route-53-routing-policies']
---

> **In one line:** Elastic Load Balancing distributes incoming application traffic automatically across multiple targets and AZs.

## The idea
Single servers inevitably fail or exhaust capacity. **Elastic Load Balancing (ELB)** automatically distributes incoming application traffic across multiple compute targets—such as EC2 instances, ECS containers, and IP addresses—in one or more Availability Zones.

AWS provides two primary modern load balancers:
- **Application Load Balancer (ALB - Layer 7):** Operates at the request level (HTTP/HTTPS).
  - Understands application-layer data: routes traffic based on HTTP headers, cookies, URL paths (e.g. `/api` vs `/static`), and hostnames.
  - Terminates TLS/SSL certificates using AWS Certificate Manager (ACM).
  - Integrates natively with containerized microservices on Amazon ECS and AWS Lambda.
  - Supports WebSockets, HTTP/2, and redirects (e.g. automatic HTTP-to-HTTPS redirection).
- **Network Load Balancer (NLB - Layer 4):** Operates at the transport layer (TCP/UDP/TLS).
  - Built for ultra-high throughput and extreme performance, capable of handling **millions of requests per second** with ultra-low single-digit microsecond latency.
  - Supports static Anycast IP addresses and Elastic IPs per Availability Zone.
  - Ideal for real-time multiplayer gaming, financial trading platforms, and IoT MQTT protocols.

## See it
| Feature | Application Load Balancer (ALB) | Network Load Balancer (NLB) |
|---|---|---|
| OSI Layer | Layer 7 (Application: HTTP/HTTPS) | Layer 4 (Transport: TCP/UDP/TLS) |
| Routing Criteria | Path, host header, query string, cookies | IP protocol, source/destination port |
| Latency Profile | Milliseconds (~10–20 ms) | Microseconds (< 5 ms) |
| Static IP Support | Dynamic DNS name only | Static Elastic IP per Availability Zone |
| Primary Use Case | Web applications, REST APIs, microservices | Ultra-low latency, raw TCP, gaming, IoT |

```bash
# Create an internet-facing Application Load Balancer spanning two public subnets
aws elbv2 create-load-balancer \
  --name "production-web-alb" \
  --type application \
  --scheme internet-facing \
  --subnets subnet-public1a-id subnet-public1b-id \
  --security-groups sg-web-alb-id
```

## Go deeper
Cross-Zone Load Balancing distributes incoming traffic evenly across all registered targets across all enabled Availability Zones, rather than distributing traffic evenly across zones. Cross-Zone Load Balancing is enabled by default on ALBs, but is optional and disabled by default on NLBs to minimize inter-AZ network transit charges.

Resilience engineering on AWS incorporates Chaos Engineering practices supported by AWS Fault Injection Simulator (FIS). By intentionally injecting controlled stress—such as simulating sudden AZ power failures, network latency spikes, or database failovers—teams validate that automated health checks, load balancers, and auto-scaling groups recover without human intervention.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- An ALB requires at least two public subnets in different Availability Zones; attempting to create an ALB in a single subnet will fail.
- ALBs do not provide static IP addresses; DNS records pointing to an ALB must use Route 53 Alias records or CNAMEs.

## Remember
- ALBs operate at Layer 7 (HTTP/HTTPS) and route traffic based on URL paths, hosts, and headers.
- NLBs operate at Layer 4 (TCP/UDP) for extreme throughput, static IPs, and ultra-low latency.
- Elastic Load Balancers automatically route around unhealthy instances based on health checks.
