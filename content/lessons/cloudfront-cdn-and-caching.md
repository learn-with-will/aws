---
slug: cloudfront-cdn-and-caching
title: "Amazon CloudFront Edge Caching"
topic: integration-and-edge
kind: concept
summary: "Accelerate web delivery by caching static and dynamic content across hundreds of edge locations."
tags: ['cloudfront', 'cdn', 'caching', 'edge']
related: ['cloudfront-security-and-certificates', 'route-53-hosted-zones-and-records', 'edge-locations-and-points-of-presence']
---

> **In one line:** Amazon CloudFront is a global CDN caching static and dynamic web content at edge locations near users.

## The idea
**Amazon CloudFront** is AWS's high-speed Content Delivery Network (CDN) that securely delivers data, videos, applications, and APIs to users globally with low latency and high transfer speeds.

CloudFront architecture:
- **Origin Server:** The source of truth for your content. Can be an **Amazon S3 bucket**, an **Application Load Balancer (ALB)**, an **Amazon EC2 instance**, or any custom external HTTP server.
- **Distribution:** The core CloudFront configuration entity identified by a unique domain name (e.g. `d111111abcdef8.cloudfront.net`).
- **Edge Locations:** When a user requests content, CloudFront routes the request to the nearest edge location.
  - **Cache Hit:** The edge location immediately returns the cached asset in single-digit milliseconds.
  - **Cache Miss:** The edge location retrieves the file from your origin over the private AWS global fiber network, caches it locally for subsequent users, and returns it.
- **Cache Behaviors:** Path-pattern rules (e.g. `/static/*` vs `/api/*`) defining cache durations (TTL), allowed HTTP methods, cookie forwarding, and origin routing.

## See it
```text
User Request Flow with CloudFront:
User (London) ──► London Edge Location ──(Cache Hit?)──► Fast Response (5ms)
                         │
                    Cache Miss
                         ▼
             AWS Private Global Backbone
                         │
                         ▼
            Origin Server (S3 in us-east-1)
```

```bash
# Create a CloudFront cache invalidation to purge updated files from edge caches
aws cloudfront create-invalidation \
  --distribution-id EDFDVBD632BHDS5 \
  --paths "/index.html" "/assets/*"
```

| Caching Parameter | Default Value | Purpose |
|---|---|---|
| Minimum TTL | 0 seconds | The lowest duration an object is cached |
| Default TTL | 86,400 seconds (24 hours) | Standard cache lifetime if origin sets no headers |
| Maximum TTL | 31,536,000 seconds (365 days) | The upper limit an object remains cached |

## Go deeper
CloudFront supports dynamic content acceleration. Even for uncacheable dynamic API calls (POST/PUT requests), CloudFront establishes optimized, persistent TCP/TLS connections from edge locations to your origin over the private AWS global network, bypassing public internet routing hops and packet loss.

Event-driven architectures utilize dead-letter queues (DLQs) and automated replay capabilities to guarantee message processing reliability. When consumer microservices fail to process messages after maximum retry thresholds, messages route safely to a DLQ for inspection, preventing poison-pill messages from blocking processing pipelines while preserving operational telemetry.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Frequent wildcard cache invalidations (/*) can incur billing fees after the first 1,000 free invalidation paths per month; use versioned filenames (style.v2.css).
- Forwarding all HTTP request headers or cookies disables caching entirely, turning every request into an origin cache miss.

## Remember
- CloudFront caches content at global edge locations to minimize latency for end users.
- Origins can be Amazon S3 buckets, ALBs, EC2 instances, or custom on-premises web servers.
- Cache Behaviors define caching policies, TTLs, and origin routing based on URL path patterns.
