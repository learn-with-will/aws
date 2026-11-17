---
slug: three-tier-web-architecture
title: "Three-Tier Production Web Architecture"
topic: production-architecture
kind: pattern
summary: "Assemble a secure, highly available reference architecture with web, application, and database tiers."
tags: ['three-tier', 'architecture', 'reference-design', 'production']
related: ['tracing-an-end-to-end-request', 'verifying-against-the-six-pillars', 'the-six-pillars-of-architecture']
---

> **In one line:** A three-tier architecture separates presentation, application logic, and database storage into isolated private tiers.

## The idea
The **Three-Tier Web Architecture** is the industry-standard enterprise design pattern for deploying secure, scalable, and highly available web applications on AWS.

The Three Architectural Tiers:
1. **Public Web / Presentation Tier:**
   - Deployed across **public subnets** in at least two Availability Zones.
   - Hosts an **Application Load Balancer (ALB)** protected by AWS WAF and AWS Shield.
   - Terminates client SSL/TLS connections and balances incoming HTTP/HTTPS traffic across backend application instances.
   - Houses NAT Gateways to provide outbound internet connectivity for private subnets.
2. **Private Application / Logic Tier:**
   - Deployed across **private subnets** in multiple Availability Zones.
   - Hosts stateless application servers (EC2 instances in an Auto Scaling group, or ECS Fargate container tasks).
   - Has **zero direct public internet access**. Inbound traffic is accepted exclusively from the ALB Security Group on the application port (e.g. port 8080).
3. **Private Database / Storage Tier:**
   - Deployed across **isolated private database subnets** spanning multiple Availability Zones.
   - Hosts a managed relational database cluster (e.g. Amazon RDS Multi-AZ or Amazon Aurora).
   - Inbound traffic is strictly restricted to incoming requests from the Application Tier Security Group on the database port (e.g. port 5432 for PostgreSQL).

## See it
```text
Three-Tier Reference Architecture Diagram:
                       [ Users on Internet ]
                                 │
                                 ▼
                     [ Route 53 DNS + CloudFront ]
                                 │
                     [ AWS WAF / Edge Defense ]
                                 │
        ┌────────────────────────┴────────────────────────┐
        ▼                                                 ▼
[ Public Subnet - AZ1 ]                           [ Public Subnet - AZ2 ]
│ [ Application Load Balancer ] ─────────────────►│ [ ALB Cross-Zone ]    │
│ [ NAT Gateway - AZ1 ]                           │ [ NAT Gateway - AZ2 ] │
└───────┬─────────────────────────────────────────────────┬───────────────┘
        ▼                                                 ▼
[ Private App Subnet - AZ1 ]                      [ Private App Subnet - AZ2 ]
│ [ EC2 / Fargate App Task ]                      │ [ EC2 / Fargate App Task ] │
│ (Security Group: Allow ALB only)                │ (Security Group: Allow ALB)│
└───────┬─────────────────────────────────────────────────┬───────────────┘
        ▼                                                 ▼
[ Private DB Subnet - AZ1 ]                       [ Private DB Subnet - AZ2 ]
│ [ Amazon RDS Primary ] ◄──(Sync Replication)───►│ [ Amazon RDS Standby ]    │
│ (Security Group: Allow App Tier only)           │ (Passive Standby)         │
└─────────────────────────────────────────────────┴───────────────────────────┘
```

> **Tip:** Keep the web/application tier completely stateless by storing session state in Amazon ElastiCache (Redis) or DynamoDB, allowing seamless horizontal scaling.

## Go deeper
Security between tiers is enforced using **Chained Security Groups** (referencing Security Group IDs instead of IP CIDR blocks). The Application Tier Security Group allows inbound traffic where `Source = sg-alb-id`. The Database Security Group allows inbound traffic where `Source = sg-app-id`. If an application server's IP changes during auto-scaling, access is automatically maintained without modifying firewall rules.

## Watch out
- Placing databases in public subnets with public IP addresses violates standard compliance regulations.
- Hardcoding private IP addresses between tiers instead of relying on load balancer DNS and Security Group references.

## Remember
- Three-tier architecture isolates the Web Presentation, Application Logic, and Database tiers.
- Application and database tiers reside strictly in private subnets with no public internet routing.
- Chained security groups allow traffic between tiers based on Security Group IDs rather than static IPs.
