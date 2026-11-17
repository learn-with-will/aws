---
slug: ha-fault-tolerance-redundancy
title: "High Availability vs Fault Tolerance"
topic: scaling-and-resilience
kind: concept
summary: "Distinguish High Availability (system remains operational) from Fault Tolerance (zero service disruption)."
tags: ['high-availability', 'fault-tolerance', 'redundancy', 'sla']
related: ['multi-az-resilience-patterns', 'rto-and-rpo-metrics', 'disaster-recovery-strategies']
---

> **In one line:** High Availability minimizes downtime, while Fault Tolerance delivers continuous service with zero interruption.

## The idea
System reliability terminology is frequently confused in cloud engineering. Understanding the precise architectural distinctions determines infrastructure design and cost:

- **Redundancy:** The practice of duplicating critical components so that a backup is available if the primary component fails. Redundancy is the technical foundation of both HA and fault tolerance.
- **High Availability (HA):** A design approach ensuring an agreed-upon level of operational performance and uptime (e.g. 99.99% "four nines", or 52 minutes of downtime per year).
  - HA systems can experience brief degradations or momentary failover pauses while backup components initialize.
  - Example: Multi-AZ Amazon RDS. If the primary database fails, RDS automatically promotes the standby replica in 60 to 120 seconds. Transactions pause briefly during failover, but the application recovers automatically.
- **Fault Tolerance (FT):** The ability of a system to continue operating properly without interruption even if one or more components fail.
  - Zero downtime and zero transaction loss.
  - Example: Active-active multi-AZ web servers behind an ALB. If an instance or entire AZ fails, remaining servers continue handling requests immediately without a single second of dropped traffic.
  - Fault tolerance requires duplicate, fully powered active resources running simultaneously, significantly increasing cost.

## See it
| Characteristic | High Availability (HA) | Fault Tolerance (FT) |
|---|---|---|
| Service Interruption | Brief automated failover (seconds to minutes) | Zero downtime; continuous seamless operation |
| Infrastructure Cost | Moderate (standby or warm resources) | High (fully active duplicate capacity running 24/7) |
| Typical Metric | 99.9% to 99.99% uptime SLA | 99.999% ("five nines") or 100% operational continuity |
| Example in AWS | Amazon RDS Multi-AZ standby failover | Multi-AZ ALB with active-active EC2 / ECS tasks |

```bash
# Verify RDS Multi-AZ high availability configuration
aws rds describe-db-instances \
  --db-instance-identifier "my-prod-database" \
  --query "DBInstances[0].[DBInstanceIdentifier,MultiAZ,SecondaryAvailabilityZone]" \
  --output table
```

## Go deeper
The "Nines" of availability translate directly to allowable annual downtime:
- 99% (Two Nines): 3 days, 15 hours of downtime per year.
- 99.9% (Three Nines): 8 hours, 45 minutes of downtime per year.
- 99.99% (Four Nines): 52 minutes, 35 seconds of downtime per year.
- 99.999% (Five Nines): 5 minutes, 15 seconds of downtime per year.
Each additional nine typically increases infrastructure costs exponentially.

Resilience engineering on AWS incorporates Chaos Engineering practices supported by AWS Fault Injection Simulator (FIS). By intentionally injecting controlled stress—such as simulating sudden AZ power failures, network latency spikes, or database failovers—teams validate that automated health checks, load balancers, and auto-scaling groups recover without human intervention.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Promising 100% fault tolerance to stakeholders without budgeting for duplicate active-active multi-Region infrastructure.
- Overlooking single points of failure in third-party SaaS dependencies that bypass your internal HA architectures.

## Remember
- High Availability minimizes downtime and recovers automatically via rapid failovers.
- Fault Tolerance provides zero service disruption through redundant, simultaneously active components.
- Every additional "nine" of availability increases system complexity and infrastructure costs.
