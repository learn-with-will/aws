---
slug: ec2-pricing-models
title: "EC2 Pricing Models"
topic: compute-ec2
kind: concept
summary: "Optimize spend across On-Demand, Savings Plans, Reserved Instances, and Spot Instances."
tags: ['pricing', 'spot', 'savings-plans', 'reserved-instances']
related: ['ec2-virtual-servers', 'cost-optimization-levers', 'aws-pricing-fundamentals']
---

> **In one line:** Choose On-Demand for flexibility, Savings Plans for steady workloads, and Spot for fault-tolerant computing discounts.

## The idea
Compute is often the largest line item on an AWS bill. EC2 offers four primary purchasing models to optimize cost based on commitment and availability requirements:

- **On-Demand:** You pay for compute capacity by the second with no long-term commitment. You can launch, stop, or terminate instances at any time. Ideal for unpredictable workloads, new applications with unknown traffic, and short-term development environments. This is the most flexible and highest hourly rate option.
- **Savings Plans / Reserved Instances (RI):** You commit to a consistent amount of compute usage (measured in $/hour) for a 1-year or 3-year term. In exchange, AWS grants up to a **72% discount** compared to On-Demand rates.
  - **Compute Savings Plans:** Highly flexible; applies discounts automatically across EC2, AWS Lambda, and AWS Fargate regardless of instance family, size, OS, or Region.
  - **EC2 Instance Savings Plans:** Commit to an instance family within a specific Region for higher discounts (up to 72%).
- **Spot Instances:** Access spare AWS compute capacity at up to a **90% discount** off On-Demand prices.
  - **The Catch:** AWS can reclaim a Spot instance at any time with a **two-minute warning** if capacity is needed for On-Demand customers. Ideal for fault-tolerant, stateless, or batch processing jobs.
- **Dedicated Hosts:** A physical server fully dedicated for your use, satisfying strict regulatory compliance and existing per-socket software licensing models.

## See it
| Pricing Model | Commitment | Discount | Interruption Risk | Best Workloads |
|---|---|---|---|---|
| On-Demand | None (per second) | 0% (baseline) | None | Unpredictable traffic, dev/test, initial prototypes |
| Savings Plans | 1 or 3 years ($/hr) | Up to 72% | None | Consistent steady-state production workloads |
| Spot Instances | None | Up to 90% | 2-minute warning interruption | Batch jobs, big data, CI/CD runners, stateless APIs |
| Dedicated Hosts | None or 1–3 years | Variable | None | Per-socket enterprise licenses (Windows, Oracle) |

```bash
# Request a Spot instance specifying a maximum hourly price
aws ec2 run-instances \
  --image-id ami-0c55b159cbfafe1f0 \
  --instance-type c6g.xlarge \
  --instance-market-options '{"MarketType":"spot","SpotOptions":{"SpotInstanceType":"one-time"}}'
```

## Go deeper
Spot Fleets and Auto Scaling groups can combine multiple instance types and purchasing models in a single pool. For example, a fleet can run 20% baseline capacity on On-Demand or Savings Plans, and scale the remaining 80% dynamically using diversified Spot pools across multiple Availability Zones.

Production compute architectures increasingly leverage mixed instance Auto Scaling groups that dynamically blend On-Demand, Savings Plans, and diversified Spot instance pools across multiple Availability Zones. This strategy maximizes availability while lowering overall compute costs by up to 70%, with automated capacity rebalancing proactively replacing Spot instances prior to two-minute reclamation warnings.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Never run stateful, single-instance databases (like standalone MySQL) on Spot instances; sudden reclamation will cause service outages.
- Purchasing a 3-year Standard Reserved Instance locks you to a specific instance type and Region without flexibility to adopt newer generations.

## Remember
- On-Demand offers maximum flexibility with zero commitment but the highest hourly cost.
- Savings Plans provide up to 72% discounts in exchange for a 1-year or 3-year steady-state commitment.
- Spot Instances offer up to 90% savings for fault-tolerant workloads that can withstand a two-minute interruption warning.
