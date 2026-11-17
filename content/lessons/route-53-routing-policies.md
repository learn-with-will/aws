---
slug: route-53-routing-policies
title: "Route 53 Routing Policies"
topic: integration-and-edge
kind: technique
summary: "Route traffic intelligently with Simple, Weighted, Latency, Failover, Geolocation, and Multivalue policies."
tags: ['routing-policies', 'latency-routing', 'failover', 'route53']
related: ['route-53-hosted-zones-and-records', 'disaster-recovery-strategies', 'cloudfront-cdn-and-caching']
---

> **In one line:** Route 53 routing policies determine how DNS queries are resolved based on latency, geography, health, and weights.

## The idea
When creating DNS records in Route 53, the **Routing Policy** determines how Route 53 responds to DNS queries from end users:

- **Simple Routing:** Standard single-resource routing. Responds with one or more IP addresses selected randomly (cannot use health checks).
- **Weighted Routing:** Distributes traffic based on assigned percentage weights (e.g. 90% of traffic to production servers, 10% to a canary release testing new code).
- **Latency-Based Routing:** Directs user requests to the AWS Region that provides the **lowest network latency** for that specific user.
- **Failover Routing:** Configures an active-passive disaster recovery pair. Route 53 directs traffic to the primary resource as long as it passes health checks; if it fails, Route 53 automatically flips DNS resolution to the secondary recovery site.
- **Geolocation Routing:** Routes traffic based on the **geographic location of the user** (by continent, country, or US state). Ideal for localized content, language display, or licensing restrictions.
- **Geoproximity Routing:** Routes traffic based on the geographic distance of the user and your resources, with customizable "bias" boundaries.
- **Multivalue Answer Routing:** Returns up to eight healthy IP records in response to a query, acting as a lightweight DNS-based load balancer.

## See it
| Routing Policy | Primary Decision Factor | Common Architectural Use Case |
|---|---|---|
| Simple | Single endpoint | Basic websites, static IPs |
| Weighted | Proportional percentages | A/B testing, Canary deployments, blue/green cutover |
| Latency-Based | Lowest network round-trip time | Multi-Region applications serving global users |
| Failover | Active-passive health check status | Automated multi-Region disaster recovery |
| Geolocation | User country / continent | Language localization, legal content compliance |
| Multivalue | Random selection among healthy targets | DNS-level client-side load balancing |

```bash
# Configure Latency-Based Routing pointing to us-east-1
aws route53 change-resource-record-sets \
  --hosted-zone-id Z1234567890ABC \
  --change-batch '{
    "Changes": [{
      "Action": "UPSERT",
      "ResourceRecordSet": {
        "Name": "api.example.com",
        "Type": "A",
        "SetIdentifier": "us-east-1-endpoint",
        "Region": "us-east-1",
        "TTL": 60,
        "ResourceRecords": [{"Value": "198.51.100.10"}]
      }
    }]
  }'
```

## Go deeper
Route 53 Health Checks run from over 60 monitoring locations around the globe, checking your endpoint every 30 seconds (or 10 seconds for fast interval checks). When three consecutive checks fail, Route 53 flags the target unhealthy and triggers DNS failover.

## Watch out
- DNS caching by ISPs can delay failover; always set low TTLs (e.g. 60 seconds) on records participating in Failover or Weighted routing.
- Geolocation routing does not guarantee closest latency; use Latency-Based routing when performance is the primary goal.

## Remember
- Weighted routing enables canary deployments and A/B testing by splitting traffic percentages.
- Latency-Based routing automatically steers users to the AWS Region with the lowest network latency.
- Failover routing pairs with Route 53 health checks to automate active-passive disaster recovery.
