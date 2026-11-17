---
slug: cost-optimization-levers
title: "Practical Cost Optimization Levers"
topic: production-architecture
kind: technique
summary: "Cut cloud spend through instance rightsizing, commitment savings, storage lifecycle rules, and deleting zombies."
tags: ['cost-optimization', 'rightsizing', 'savings-plans', 'cleanup']
related: ['aws-pricing-fundamentals', 'aws-cost-tools', 'ec2-pricing-models']
---

> **In one line:** Optimize cloud spend by rightsizing instances, committing with Savings Plans, tiering storage, and purging waste.

## The idea
Effective cloud financial management (FinOps) relies on four actionable optimization levers:

1. **Rightsizing Compute Instances:**
   - Over-provisioning is the leading source of wasted cloud spend. Many virtual machines run at less than 10% average CPU utilization.
   - Use AWS Compute Optimizer to identify underutilized instances and scale them down to smaller sizes (e.g. from `m6i.xlarge` to `m6i.large`) or transition to Graviton (`m7g.large`).
2. **Purchasing Options (Commitment Discounts):**
   - Never run steady-state production workloads on On-Demand pricing.
   - Adopt **Compute Savings Plans** (1-year or 3-year commitments) to secure up to a **72% discount** across EC2, Fargate, and Lambda.
   - Use Spot Instances for fault-tolerant batch processing and CI/CD workers (up to 90% discount).
3. **Storage Tiering and Lifecycles:**
   - Implement S3 Intelligent-Tiering to automatically move inactive objects to cheaper tiers.
   - Configure S3 Lifecycle rules to expire stale logs and move archives to Glacier Deep Archive.
4. **Decommissioning "Zombie" Resources:**
   - Delete unattached EBS volumes left behind by terminated instances.
   - Release unassociated Elastic IPs (AWS charges for unassigned public IPs).
   - Delete abandoned manual snapshots and old RDS backups.

## See it
```bash
# Find all unattached, idle EBS volumes wasting money
aws ec2 describe-volumes \
  --filters "Name=status,Values=available" \
  --query "Volumes[*].[VolumeId,Size,CreateTime]" \
  --output table

# Delete an obsolete unattached volume
aws ec2 delete-volume --volume-id vol-0123456789abcdef0

# Query AWS Compute Optimizer recommendations for over-provisioned instances
aws compute-optimizer get-ec2-instance-recommendations
```

> **Tip:** Purchase Compute Savings Plans after right-sizing instance sizes; Savings Plans offer up to 72% discounts with flexibility across EC2, Fargate, and Lambda.

## Go deeper
AWS Compute Optimizer leverages machine learning to analyze CloudWatch utilization telemetry over a 14-day history. It evaluates CPU, memory, EBS storage bandwidth, and network metrics, recommending specific smaller instance sizes or Graviton upgrades while reporting projected monthly savings and risk levels.

Continuous architectural health is evaluated using the AWS Well-Architected Tool directly in the management console. Organizations perform periodic milestones reviews against official AWS lens standards (such as the Serverless Lens, SaaS Lens, or Financial Services Lens), surfacing high-risk issues and generating actionable remediation plans to align with cloud-native best practices.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Downsizing instances without verifying memory utilization; basic CloudWatch metrics do not report RAM without the Unified Agent.
- Purchasing 3-year all-upfront Savings Plans before right-sizing workloads; always downsize first before committing to hourly spend.

## Remember
- Rightsizing adjusts over-provisioned instances to match actual workload resource demands.
- Savings Plans and Spot instances reduce compute costs by up to 72% and 90% respectively.
- Regularly audit and delete idle "zombie" resources like unattached EBS volumes and unallocated Elastic IPs.
