---
slug: ebs-vs-instance-store
title: "EBS vs Instance Store Storage"
topic: compute-ec2
kind: concept
summary: "Contrast persistent network-attached EBS volumes with high-IOPS ephemeral instance store disks."
tags: ['ebs', 'instance-store', 'storage', 'block-storage']
related: ['ebs-volume-types-and-snapshots', 'ec2-virtual-servers', 's3-buckets-and-objects']
---

> **In one line:** EBS provides persistent network block storage that survives instance stops, while Instance Store is ephemeral physical disk.

## The idea
When selecting block-level storage for EC2 instances, you choose between two fundamentally different physical storage architectures:

- **Amazon Elastic Block Store (EBS):** High-performance network-attached block storage designed for persistence.
  - EBS volumes behave like raw physical hard drives or SSDs that connect across the local data center network.
  - An EBS volume is physically independent of the EC2 host. If the instance stops or terminates, the EBS volume and all its data **persist intact**.
  - Volumes are automatically replicated within a single Availability Zone to protect against component failure.
  - You can dynamically increase volume size or adjust performance without stopping the running instance.
- **Amazon EC2 Instance Store (Ephemeral Storage):** High-speed physical NVMe or SATA SSD disks physically attached to the underlying motherboard of the host server.
  - Delivers ultra-high IOPS, lowest possible read/write latency, and massive sequential throughput.
  - **Data is ephemeral:** If the instance is stopped, terminated, or suffers underlying hardware host failure, **all data stored on the instance store is permanently lost**. Data survives operating system reboots only.

## See it
| Feature | Amazon EBS Volume | EC2 Instance Store |
|---|---|---|
| Physical Attachment | Network-attached (dedicated fiber network) | Directly attached to host motherboard |
| Data Persistence | Persists across instance stops and restarts | Ephemeral (wiped when instance stops or fails) |
| Snapshot Capability | Point-in-time snapshots saved to S3 | Manual software backups required |
| Performance Profile | Predictable provisioned IOPS (gp3, io2) | Millions of physical direct IOPS |
| Primary Use Case | Boot disks, relational databases, persistent files | High-speed cache, scratch space, temporary buffers |

```bash
# Create an independent 50 GB gp3 EBS volume in us-east-1a
aws ec2 create-volume \
  --availability-zone us-east-1a \
  --size 50 \
  --volume-type gp3

# Attach the volume to an active instance as secondary disk /dev/sdf
aws ec2 attach-volume \
  --volume-id vol-0123456789abcdef0 \
  --instance-id i-0123456789abcdef0 \
  --device /dev/sdf
```

## Go deeper
By default, an EC2 instance's root EBS volume has the `DeleteOnTermination` attribute set to `true`, meaning deleting the instance deletes its root volume. However, additional attached EBS data volumes retain their data by default on termination unless configured otherwise.

Production compute architectures increasingly leverage mixed instance Auto Scaling groups that dynamically blend On-Demand, Savings Plans, and diversified Spot instance pools across multiple Availability Zones. This strategy maximizes availability while lowering overall compute costs by up to 70%, with automated capacity rebalancing proactively replacing Spot instances prior to two-minute reclamation warnings.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Storing critical database files or user uploads on an Instance Store disk without automated replication guarantees catastrophic data loss.
- An EBS volume is locked to a single Availability Zone; it cannot be directly attached to an instance residing in a different AZ.

## Remember
- Amazon EBS provides persistent network block storage that survives instance restarts and stops.
- EC2 Instance Store provides ultra-high IOPS local disk that is ephemeral and lost when the instance stops.
- EBS volumes are bound to a single Availability Zone and cannot span across multiple AZs directly.
