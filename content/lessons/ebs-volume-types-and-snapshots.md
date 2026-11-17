---
slug: ebs-volume-types-and-snapshots
title: "EBS Volume Types and Snapshots"
topic: compute-ec2
kind: technique
summary: "Choose between gp3, io2, and st1 volumes, and create point-in-time snapshots stored in S3."
tags: ['ebs', 'gp3', 'snapshots', 'backup']
related: ['ebs-vs-instance-store', 'ec2-virtual-servers', 's3-durability-and-consistency']
---

> **In one line:** Choose between gp3 and io2 volume types, and back up block storage using point-in-time incremental snapshots.

## The idea
Amazon EBS offers several volume types optimized for different cost and performance profiles:

- **General Purpose SSD (gp3):** The modern default for virtually all workloads. Baseline performance delivers 3,000 IOPS and 125 MB/s throughput regardless of volume size, and costs 20% less than older gp2 volumes. You can independently scale storage capacity, IOPS, and throughput without resizing the volume.
- **Provisioned IOPS SSD (io2 / io2 Block Express):** Designed for mission-critical, latency-sensitive database workloads requiring sub-millisecond latency and up to 256,000 IOPS with 99.999% volume durability.
- **Throughput Optimized HDD (st1):** Low-cost spinning disk storage for frequently accessed, large sequential datasets like big data log analysis and data lakes.
- **Cold HDD (sc1):** Lowest-cost magnetic storage for infrequently accessed sequential workloads.

**EBS Snapshots:**
Snapshots are point-in-time, incremental backups of EBS volumes stored in Amazon S3. The first snapshot copies the entire volume; subsequent snapshots save only the specific storage blocks that changed since the previous snapshot, saving storage costs.

## See it
```bash
# Create a point-in-time snapshot of an active EBS volume
aws ec2 create-snapshot \
  --volume-id vol-0123456789abcdef0 \
  --description "Nightly production database backup" \
  --tag-specifications 'ResourceType=snapshot,Tags=[{Key=Environment,Value=Production}]'

# Restore a snapshot to a new EBS volume in a different Availability Zone
aws ec2 create-volume \
  --snapshot-id snap-0123456789abcdef0 \
  --availability-zone us-east-1b \
  --volume-type gp3 \
  --iops 4000 \
  --throughput 250
```

| EBS Type | Technology | Max IOPS | Best For |
|---|---|---|---|
| `gp3` | SSD | 16,000 | Boot volumes, web servers, dev/test, balanced databases |
| `io2` | SSD | 256,000 | Mission-critical Oracle, SQL Server, SAP HANA |
| `st1` | HDD | 500 | Large streaming data, log aggregation, data warehouses |
| `sc1` | HDD | 250 | Inactive cold archives requiring block storage |

## Go deeper
AWS Data Lifecycle Manager (DLM) automates the creation, retention, and deletion of EBS snapshots based on tags. You define policies (e.g. create a snapshot every 12 hours and retain 14 days of backups) without writing custom Lambda cron jobs.

Production compute architectures increasingly leverage mixed instance Auto Scaling groups that dynamically blend On-Demand, Savings Plans, and diversified Spot instance pools across multiple Availability Zones. This strategy maximizes availability while lowering overall compute costs by up to 70%, with automated capacity rebalancing proactively replacing Spot instances prior to two-minute reclamation warnings.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Continuing to use older gp2 volumes wastes budget; migrate existing volumes to gp3 online without downtime for immediate savings.
- EBS snapshots are incremental, but deleting an intermediate snapshot does not corrupt newer snapshots; AWS manages block references safely.

## Remember
- Amazon EBS gp3 is the recommended baseline volume type, allowing independent IOPS and throughput scaling.
- EBS snapshots are point-in-time incremental backups stored with 11 nines durability in Amazon S3.
- Snapshots can be restored into new EBS volumes in any Availability Zone within the same Region.
