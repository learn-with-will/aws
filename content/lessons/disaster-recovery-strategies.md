---
slug: disaster-recovery-strategies
title: "Four Cloud Disaster Recovery Strategies"
topic: scaling-and-resilience
kind: pattern
summary: "Evaluate Backup & Restore, Pilot Light, Warm Standby, and Multi-Region Active-Active strategies."
tags: ['disaster-recovery', 'pilot-light', 'warm-standby', 'multi-region']
related: ['rto-and-rpo-metrics', 'multi-az-resilience-patterns', 'ha-fault-tolerance-redundancy']
---

> **In one line:** AWS defines four disaster recovery strategies balancing cost against recovery speed and data loss.

## The idea
When preparing for catastrophic regional failures, AWS outlines four standardized disaster recovery strategies ranging from low cost with higher recovery times to zero downtime with higher cost:

1. **Backup and Restore (Hours):** Lowest cost, highest RTO/RPO. Data is backed up to S3 and replicated to a secondary Region using AWS Backup or S3 Cross-Region Replication. In a disaster, infrastructure is rebuilt from scratch using IaC (CloudFormation/Terraform) and data is restored from snapshots.
2. **Pilot Light (Tens of Minutes):** Core critical components—primarily data and databases—are kept continuously live and running in the recovery Region (e.g. an active read replica). Compute instances are not running, but AMIs and Launch Templates are ready. During failover, the database is promoted and compute auto-scaling groups scale out quickly.
3. **Warm Standby (Minutes):** A scaled-down but fully functional copy of the entire production environment runs 24/7 in the secondary Region. It handles minimal traffic or health check tests. During a disaster, the standby environment scales up instances and DNS shifts traffic.
4. **Multi-Region Active-Active (Seconds / Zero):** Full production capacity runs simultaneously across two or more Regions. Global traffic routing (Route 53 or CloudFront) distributes live traffic. If Region A fails, 100% of traffic routes instantly to Region B with zero downtime.

## See it
| DR Strategy | Cost | Complexity | RTO (Recovery Time) | RPO (Data Loss) |
|---|---|---|---|---|
| Backup & Restore | $ (Lowest) | Low | Hours | Hours (snapshot schedule) |
| Pilot Light | $$ | Medium | Tens of minutes | Minutes (continuous DB sync) |
| Warm Standby | $$$ | High | Minutes | Seconds to minutes |
| Multi-Region Active-Active | $$$$ (Highest) | Very High | Seconds (real-time) | Near zero |

```bash
# Pilot light pattern: promote a cross-Region RDS read replica during a regional disaster
aws rds promote-read-replica \
  --region us-west-2 \
  --db-instance-identifier "my-dr-replica"
```

## Go deeper
AWS Elastic Disaster Recovery (AWS DRS) minimizes compute costs for DR by continuously replicating on-premises or cloud block storage into low-cost staging EBS volumes in AWS. Full-sized compute instances are launched only when a failover is declared or during periodic drill tests.

Resilience engineering on AWS incorporates Chaos Engineering practices supported by AWS Fault Injection Simulator (FIS). By intentionally injecting controlled stress—such as simulating sudden AZ power failures, network latency spikes, or database failovers—teams validate that automated health checks, load balancers, and auto-scaling groups recover without human intervention.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Choosing Active-Active when the business only requires an RTO of 4 hours wastes significant budget.
- Neglecting cross-Region database replication lag; asynchronous replication over distance can still lose seconds of transactions during sudden regional failure.

## Remember
- Backup & Restore is the most economical strategy, suitable for non-critical systems.
- Pilot Light keeps data synchronized while provisioning compute only after a disaster.
- Multi-Region Active-Active delivers near-zero downtime and near-zero data loss at the highest cost.
