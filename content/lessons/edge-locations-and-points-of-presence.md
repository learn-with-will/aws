---
slug: edge-locations-and-points-of-presence
title: "Edge Locations and Points of Presence"
topic: cloud-foundations
kind: concept
summary: "Deliver low-latency caching and DNS routing globally using CloudFront edge locations."
tags: ['edge-locations', 'cloudfront', 'route53', 'caching']
related: ['regions-and-availability-zones', 'cloudfront-cdn-and-caching', 'route-53-hosted-zones-and-records']
---

> **In one line:** Edge locations are globally distributed data centers that cache content close to end users to minimize latency.

## The idea
While AWS Regions host compute instances and databases, hundreds of globally distributed **Edge Locations** bring content and DNS resolution closer to users worldwide.

- **Points of Presence (PoPs):** Network connection hubs deployed in major population centers around the globe. PoPs host edge locations and Regional Edge Caches.
- **Amazon CloudFront:** AWS's Content Delivery Network (CDN) uses edge locations to cache static files, stream media, and terminate TLS connections near the end user.
- **Amazon Route 53:** The AWS global Domain Name System (DNS) service answers user DNS queries directly from the nearest edge location for rapid name resolution.
- **AWS Global Accelerator:** Routes user traffic through the nearest edge location directly onto the private AWS global fiber backbone, bypassing unpredictable public internet congestion.

Deploying edge locations decouples user response latency from physical distance. A customer in Sydney accessing an application hosted in North Virginia receives cached assets in milliseconds from an Australian edge location rather than traversing undersea cables on every request.

## See it
| Feature | AWS Region | Availability Zone | Edge Location |
|---|---|---|---|
| Primary Purpose | Run compute, DBs, and core services | Fault-tolerant data centers in a Region | Low-latency caching & DNS routing |
| Count | ~30+ globally | ~100+ globally | Hundreds in major metro areas |
| Compute Power | Full virtual servers (EC2, ECS) | Dedicated host capacity | Lightweight edge functions (CloudFront Functions) |
| User Proximity | Regional hub | Regional hub | Immediate local metropolitan area |

```bash
# Create a CloudFront distribution that automatically uses global edge locations
aws cloudfront create-distribution \
  --origin-domain-name my-bucket.s3.us-east-1.amazonaws.com \
  --default-root-object index.html

# Inspect distribution status
aws cloudfront list-distributions \
  --query "DistributionList.Items[*].[Id,DomainName,Status]" \
  --output table
```

## Go deeper
Regional Edge Caches sit between CloudFront edge locations and your origin servers. They have larger cache capacities than individual edge locations, ensuring that less-frequently requested content remains cached within AWS's network without repeatedly hitting your origin database.

When evaluating cloud adoption at scale, enterprise teams implement Landing Zones through AWS Control Tower. A well-architected multi-account structure establishes automated Guardrails, centralizes security logging into dedicated audit accounts, and isolates development, staging, and production environments across independent billing and failure domains to ensure compliance and operational safety.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Edge locations do not run general-purpose EC2 instances or standard RDS databases; they serve cached content, DNS, and edge scripts.
- Cache invalidations in CloudFront incur small charges after the monthly free quota; rely on versioned filenames where possible.

## Remember
- Edge locations are globally distributed points of presence that cache web content near users.
- Amazon CloudFront and Amazon Route 53 rely on edge locations for low-latency delivery and fast DNS.
- Edge locations cache content but do not host full-scale virtual servers or primary relational databases.
