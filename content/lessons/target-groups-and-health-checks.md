---
slug: target-groups-and-health-checks
title: "Target Groups and Health Checks"
topic: scaling-and-resilience
kind: technique
summary: "Route traffic to registered targets, monitor health check thresholds, and drain connections cleanly."
tags: ['target-groups', 'health-checks', 'connection-draining', 'alb']
related: ['elastic-load-balancing', 'auto-scaling-groups', 'ha-fault-tolerance-redundancy']
---

> **In one line:** Target groups register backend compute targets and continuously monitor availability via HTTP health checks.

## The idea
Load balancers do not route traffic to instances directly; they route to logical collections called **Target Groups**. A target group routes requests to one or more registered targets: EC2 instance IDs, container IP addresses, or AWS Lambda functions.

Health Checking Mechanics:
- The load balancer periodically sends health check requests (such as `HTTP GET /healthz`) to every registered target.
- **Healthy Threshold:** Number of consecutive successful responses required to mark an unhealthy target as healthy (e.g. 3 consecutive HTTP 200s).
- **Unhealthy Threshold:** Number of consecutive failed responses or timeouts required to mark a target as unhealthy (e.g. 2 consecutive 500 errors).
- Once marked unhealthy, the load balancer **immediately stops routing new requests** to that target, redirecting traffic to healthy instances.
- **Deregistration Delay (Connection Draining):** When a target is being removed or updated, the load balancer stops sending new requests while allowing active in-flight transactions a grace period (default 300 seconds) to complete cleanly before terminating.

## See it
```bash
# Create a target group for HTTP web servers
aws elbv2 create-target-group \
  --name "web-app-targets" \
  --protocol HTTP \
  --port 80 \
  --vpc-id vpc-0123456789abcdef0 \
  --health-check-protocol HTTP \
  --health-check-path "/health" \
  --healthy-threshold-count 3 \
  --unhealthy-threshold-count 2

# Register EC2 instances with the target group
aws elbv2 register-targets \
  --target-group-arn arn:aws:elasticloadbalancing:us-east-1:123456789012:targetgroup/web-app-targets/123456789 \
  --targets Id=i-0123456789abcdef0 Id=i-0abcdef1234567890
```

> **Tip:** Always configure your application to expose a lightweight `/health` endpoint that validates database and cache connectivity before returning HTTP 200.

## Go deeper
Target groups support slow-start mode. When a newly launched instance joins the target group, slow-start mode ramps up traffic gradually over a configurable window (e.g. 120 seconds). This allows JIT-compiled runtimes (like Java or .NET) and in-memory caches to warm up without being overwhelmed by immediate production traffic bursts.

Resilience engineering on AWS incorporates Chaos Engineering practices supported by AWS Fault Injection Simulator (FIS). By intentionally injecting controlled stress—such as simulating sudden AZ power failures, network latency spikes, or database failovers—teams validate that automated health checks, load balancers, and auto-scaling groups recover without human intervention.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Pointing health checks at a heavy database-intensive endpoint; if the database experiences latency, health checks fail and all instances drop simultaneously.
- Setting deregistration delay to 0 seconds in production immediately severs active customer WebSocket and HTTP upload connections.

## Remember
- Target groups register compute targets and route traffic based on load balancer listener rules.
- Health checks automatically isolate degraded instances and route traffic exclusively to healthy nodes.
- Connection draining allows in-flight HTTP requests to complete cleanly before an instance deregisters.
