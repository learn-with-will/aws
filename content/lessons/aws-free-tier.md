---
slug: aws-free-tier
title: "Understanding the AWS Free Tier"
topic: cloud-foundations
kind: concept
summary: "Learn Always Free, 12 Months Free, and Short-term trial tiers to build without surprises."
tags: ['free-tier', 'billing', 'cost-control', 'limits']
related: ['aws-account-and-root-user', 'aws-budgets-and-billing-alarms', 'capex-to-opex']
---

> **In one line:** The AWS Free Tier offers Always Free services, 12 Months Free introductory allocations, and short-term trials.

## The idea
The AWS Free Tier allows developers, students, and businesses to explore cloud services hands-on without incurring costs, provided usage remains within defined boundaries.

The Free Tier is divided into three distinct categories:
1. **Always Free:** Available indefinitely to all AWS customers regardless of account age. Includes generous quotas such as 1,000,000 free AWS Lambda requests per month, 200 million DynamoDB read/write units, and 10 custom CloudWatch metrics.
2. **12 Months Free:** Activated on the date you open your AWS account and valid for exactly 12 months. Includes 750 monthly hours of `t2.micro` or `t3.micro` Linux/Windows compute, 5 GB of standard S3 storage, and 750 hours of RDS single-AZ database compute.
3. **Short-Term Trials:** Starts when you first activate a specific service, lasting typically 30 or 60 days. Examples include Amazon GuardDuty, Amazon Inspector, and Amazon Redshift.

Understanding how monthly hours are calculated is critical. 750 hours per month covers exactly one instance running 24 hours a day for 31 days (744 hours). If you launch two instances concurrently, you consume 1,488 hours, resulting in billing for the excess 738 hours.

## See it
| Free Tier Category | Duration | Key Service Examples | What Triggers Charges |
|---|---|---|---|
| Always Free | Indefinite | Lambda (1M req), DynamoDB (25 GB), SNS (1M pub) | Exceeding monthly request or storage quotas |
| 12 Months Free | First 12 months from account sign-up | EC2 (750 hrs t2/t3.micro), S3 (5 GB), RDS (750 hrs) | Running 2+ instances concurrently, or month 13 |
| Short-Term Trials | 30–60 days from service activation | GuardDuty (30 days), SageMaker trials | Continuing to run service after trial expiration |

```bash
# 750 hours per month covers exactly one instance running 24/7 (31 days * 24 hrs = 744 hrs)
# Running TWO t3.micro instances simultaneously consumes 1,488 hours, incurring billing for 738 hours!
aws ec2 describe-instances \
  --filters "Name=instance-state-name,Values=running" \
  --query "Reservations[*].Instances[*].[InstanceId,InstanceType,LaunchTime]" \
  --output table
```

## Go deeper
Free Tier allocations are calculated across all Regions combined. For example, running one micro instance in `us-east-1` and another in `eu-west-1` consumes your 750 free hours in half a month, triggering standard on-demand billing for the remaining hours.

When evaluating cloud adoption at scale, enterprise teams implement Landing Zones through AWS Control Tower. A well-architected multi-account structure establishes automated Guardrails, centralizes security logging into dedicated audit accounts, and isolates development, staging, and production environments across independent billing and failure domains to ensure compliance and operational safety.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Running two micro EC2 instances at the same time will exhaust your 750 free monthly hours in two weeks.
- The 12 Months Free tier expires quietly after 365 days; all active resources will immediately start billing at standard rates.

## Remember
- The Free Tier includes Always Free, 12 Months Free, and Short-Term trial tiers.
- 750 free monthly compute hours cover exactly one micro instance running continuously.
- Usage beyond free quotas is automatically billed at standard on-demand rates without pausing.
