---
slug: tracing-an-end-to-end-request
title: "Tracing an End-to-End Cloud Request"
topic: production-architecture
kind: concept
summary: "Trace a user request from Route 53 DNS and CloudFront CDN through ALB, containers, to RDS and S3."
tags: ['request-tracing', 'network-flow', 'end-to-end', 'architecture']
related: ['three-tier-web-architecture', 'verifying-against-the-six-pillars', 'cloudfront-cdn-and-caching']
---

> **In one line:** Tracing a request reveals how Route 53, CloudFront, WAF, ALB, compute, and databases collaborate seamlessly.

## The idea
To synthesize how AWS services interact as a cohesive enterprise system, trace a single user request from initial browser submission to database persistence and response:

Step-by-Step Request Lifecycle:
1. **DNS Resolution (Route 53):** A user types `https://www.example.com` into a browser. Route 53 resolves the domain using an Alias record pointing to an Amazon CloudFront distribution.
2. **Edge Acceleration & DDoS Mitigation (CloudFront + Shield):** The request reaches the nearest global Edge Location. AWS Shield inspects traffic for Layer 3/4 DDoS attacks. If the request is for a cached static asset (CSS, image), CloudFront returns it immediately in 5 ms.
3. **Application Firewall Inspection (AWS WAF):** For dynamic API requests, AWS WAF inspects the HTTP headers and payload for SQL injection, cross-site scripting, and rate limits.
4. **Load Balancing & SSL Termination (ALB):** The request traverses the AWS private backbone to the Application Load Balancer in the destination Region. The ALB terminates SSL/TLS (using ACM certificates) and evaluates listener routing rules.
5. **Private Compute Execution (ECS Fargate / EC2):** The ALB routes traffic across private subnets to a healthy application container. The container assumes an IAM Task Role to obtain temporary STS credentials.
6. **Data Storage & Caching (RDS / DynamoDB / ElastiCache):** The app checks an in-memory ElastiCache Redis cluster for cached data; on a cache miss, it queries an Amazon Aurora PostgreSQL database across the private database subnet.
7. **Object Persistence (Amazon S3):** Uploaded attachments are written directly to a private S3 bucket via an S3 Gateway Endpoint.
8. **Observability & Auditing (CloudWatch + CloudTrail):** Telemetry metrics log to CloudWatch, application logs stream to CloudWatch Logs, and API interactions record in CloudTrail.

## See it
| Lifecycle Stage | Service Engaged | Key Operational Action |
|---|---|---|
| 1. DNS Resolution | Amazon Route 53 | Resolves Alias record to CloudFront edge Anycast IP |
| 2. Edge Delivery | Amazon CloudFront + Shield | Mitigates network DDoS, checks edge cache |
| 3. Layer 7 Security | AWS WAF | Inspects SQLi, XSS, rate-limiting rules |
| 4. Traffic Routing | Application Load Balancer | Terminates TLS, checks target health, routes by path |
| 5. App Processing | ECS on Fargate / EC2 | Executes business logic in isolated private subnet |
| 6. Database Commit | Amazon Aurora / RDS | Synchronous commit across Multi-AZ storage nodes |
| 7. Telemetry & Audit | CloudWatch + CloudTrail | Ingests application logs and records API audit trail |

```bash
# Trace network route and verify latency to an edge-accelerated cloud endpoint
curl -Iv https://www.example.com/api/v1/health
```

## Go deeper
**AWS X-Ray** provides distributed request tracing. By injecting a unique tracing header (`X-Amzn-Trace-Id`) at the ALB, X-Ray traces the request through API Gateway, Lambda functions, ECS containers, downstream SQL queries, and DynamoDB calls, visualizing latency bottlenecks across microservices.

Continuous architectural health is evaluated using the AWS Well-Architected Tool directly in the management console. Organizations perform periodic milestones reviews against official AWS lens standards (such as the Serverless Lens, SaaS Lens, or Financial Services Lens), surfacing high-risk issues and generating actionable remediation plans to align with cloud-native best practices.

## Watch out
- Failing to monitor distributed latency; a single slow database query in Step 6 can cause connection pool starvation at the ALB in Step 4.
- Overlooking end-to-end encryption; encrypt traffic from the ALB to backend compute instances if regulatory compliance mandates internal TLS.

## Remember
- DNS resolution and edge caching accelerate requests before traffic reaches backend AWS Regions.
- AWS WAF and ALBs filter and balance traffic across private-subnet compute tiers.
- AWS X-Ray generates end-to-end visual trace maps identifying service latencies across all tiers.
