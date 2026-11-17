---
slug: route-53-hosted-zones-and-records
title: "Route 53 Hosted Zones and Records"
topic: integration-and-edge
kind: concept
summary: "Manage DNS with Amazon Route 53 public and private hosted zones and use Alias records for AWS resources."
tags: ['route53', 'dns', 'alias-records', 'hosted-zones']
related: ['route-53-routing-policies', 'cloudfront-cdn-and-caching', 'edge-locations-and-points-of-presence']
---

> **In one line:** Amazon Route 53 is a highly available global DNS service managing domain registration, routing, and health.

## The idea
**Amazon Route 53** is AWS's highly available and scalable cloud Domain Name System (DNS) web service. It connects user requests to internet applications running on AWS (like EC2 instances, Elastic Load Balancers, or S3 buckets) as well as external infrastructure. The name "Route 53" is a reference to TCP/UDP port 53, the standard network port for DNS traffic.

Route 53 functions:
1. **Domain Name Registration:** Buy and manage domain names directly within the AWS Console.
2. **DNS Routing:** Translate human-readable names (`example.com`) into numeric IP addresses (`198.51.100.1`).
3. **Health Checking:** Monitor the health of web applications and fail over to healthy endpoints.

**Hosted Zones:**
A hosted zone is a container for DNS record sets managed together under a single domain name:
- **Public Hosted Zone:** Contains records that route internet traffic across the public internet.
- **Private Hosted Zone:** Contains records that route internal traffic strictly within one or more designated VPCs, keeping internal database hostnames (e.g. `db.internal.corp`) hidden from the public internet.

**Route 53 Alias Records:**
Standard DNS specifications prevent mapping apex/root domains (`example.com` without `www`) to a canonical name (CNAME). Route 53 solves this with **Alias Records**: an AWS-specific DNS extension that routes traffic directly to AWS resources (ALBs, CloudFront distributions, S3 website endpoints) at the zone apex without extra DNS lookup hops, provided **free of charge**.

## See it
| Record Type | Standard DNS or AWS Extension | Can Target Zone Apex (`example.com`)? | Query Cost |
|---|---|---|---|
| A Record | Standard DNS (maps hostname to IPv4) | Yes | Standard DNS query fee |
| CNAME Record | Standard DNS (maps hostname to hostname) | **No** (RFC spec forbids CNAME at root) | Standard DNS query fee |
| **Alias Record** | **AWS-specific extension** | **Yes** (maps apex to ALB/CloudFront) | **Free** for AWS resource targets |

```bash
# Create a Route 53 Alias record routing example.com to an Application Load Balancer
aws route53 change-resource-record-sets \
  --hosted-zone-id Z1234567890ABC \
  --change-batch '{
    "Changes": [{
      "Action": "UPSERT",
      "ResourceRecordSet": {
        "Name": "example.com",
        "Type": "A",
        "AliasTarget": {
          "HostedZoneId": "Z35SXDOTRQ7X7K",
          "DNSName": "production-web-alb-123456789.us-east-1.elb.amazonaws.com",
          "EvaluateTargetHealth": true
        }
      }
    }]
  }'
```

## Go deeper
When `EvaluateTargetHealth` is set to `true` on an Alias record pointing to an Application Load Balancer, Route 53 checks the health of the ALB targets. If all instances behind the ALB in that Region fail health checks, Route 53 considers the Alias record unhealthy and triggers DNS failover to an alternate Region.

## Watch out
- Attempting to create a standard CNAME record at the zone apex (example.com); DNS specifications require using a Route 53 Alias record.
- Route 53 charges a monthly fee per active hosted zone; delete unused test hosted zones to avoid recurring fees.

## Remember
- Amazon Route 53 is a globally distributed DNS service operating at edge locations worldwide.
- Private Hosted Zones resolve internal domain names strictly within designated Amazon VPCs.
- Alias records allow mapping zone apex root domains directly to AWS resources for free.
