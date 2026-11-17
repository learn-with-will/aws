---
slug: aws-pricing-fundamentals
title: "AWS Pricing Fundamentals and Drivers"
topic: production-architecture
kind: concept
summary: "Demystify AWS pricing: compute runtime hours, storage volume tiers, and outbound data transfer fees."
tags: ['pricing', 'cost-drivers', 'data-transfer', 'billing']
related: ['cost-optimization-levers', 'aws-cost-tools', 'capex-to-opex']
---

> **In one line:** AWS pricing is driven by three fundamentals: compute execution, storage capacity, and outbound data transfer.

## The idea
While AWS offers more than 200 services with individualized pricing sheets, almost all cloud spending is governed by three fundamental cost drivers:

1. **Compute (Time and Sizing):**
   - Charged for the time virtual servers or execution runtimes run.
   - EC2 instances are billed per second (minimum 60 seconds) based on instance sizing and OS.
   - Lambda is billed by execution duration (in milliseconds) multiplied by allocated memory (GB-seconds).
2. **Storage (Capacity and Retention):**
   - Charged per gigabyte-month (GB/month) stored.
   - EBS volumes bill for allocated storage provisioned (whether filled with data or empty).
   - S3 bills only for actual data stored plus per-request API fees.
3. **Data Transfer (Bandwidth):**
   - **Data Transfer IN to AWS:** **Always Free** across virtually all services from the internet.
   - **Data Transfer OUT to the Internet:** **Billed per gigabyte** on a tiered volume scale after the monthly free tier.
   - **Data Transfer Between AZs:** Traffic crossing between two Availability Zones in the same Region incurs small inter-AZ bandwidth fees in both directions.
   - **Data Transfer Between Regions:** Billed per gigabyte at standard inter-Region rates.

## See it
| Data Transfer Scenario | Billed / Free | Cost Characteristic |
|---|---|---|
| Internet ──► AWS (Inbound) | **FREE** | Zero charge across all standard services |
| AWS ──► Internet (Outbound) | **BILLED** | Tiered pricing ($0.09/GB baseline after 100 GB free) |
| Intra-AZ (Within same AZ) | **FREE** | Traffic using private IPs within the same AZ is free |
| Inter-AZ (Between AZ-A and AZ-B) | **BILLED** | Small fee per GB in each direction |
| Inter-Region (e.g. us-east-1 ──► eu-west-1) | **BILLED** | Standard inter-Region WAN transfer rates |

```bash
# Inspect your account data transfer spending via AWS Cost Explorer CLI
aws ce get-cost-and-usage \
  --time-period Start=2026-08-01,End=2026-08-25 \
  --granularity MONTHLY \
  --metrics "UnblendedCost" \
  --filter '{"Dimensions":{"Key":"USAGE_TYPE_GROUP","Values":["EC2: Data Transfer - Internet (Out)"]}}'
```

## Go deeper
To minimize data transfer costs: 1) Deploy caching with Amazon CloudFront (data transfer from AWS origins to CloudFront is free, and CloudFront outbound rates are lower than EC2 outbound rates), 2) Keep internal microservice communication within the same AZ when high availability permits, and 3) Use VPC Endpoints for S3 and DynamoDB to avoid routing internal traffic through paid NAT Gateways.

Continuous architectural health is evaluated using the AWS Well-Architected Tool directly in the management console. Organizations perform periodic milestones reviews against official AWS lens standards (such as the Serverless Lens, SaaS Lens, or Financial Services Lens), surfacing high-risk issues and generating actionable remediation plans to align with cloud-native best practices.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Assuming stopped EC2 instances cost nothing; attached EBS volumes and unattached Elastic IPs continue accruing hourly charges.
- Routing heavy internal data synchronization across public IP addresses; this incurs public data transfer fees instead of free internal routing.

## Remember
- The three fundamental AWS cost drivers are compute runtime, storage volume, and outbound data transfer.
- Inbound data transfer from the internet to AWS is always completely free.
- Outbound data transfer to the internet and inter-AZ network traffic incur bandwidth charges.
