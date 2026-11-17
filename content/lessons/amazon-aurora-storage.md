---
slug: amazon-aurora-storage
title: "Amazon Aurora Distributed Storage"
topic: databases
kind: technique
summary: "Harness cloud-native Aurora storage replicating 6 copies across 3 AZs with low latency replication."
tags: ['aurora', 'distributed-storage', 'high-performance', 'relational']
related: ['amazon-rds-architecture', 'rds-multi-az-vs-read-replicas', 'choosing-rds-vs-dynamodb']
---

> **In one line:** Amazon Aurora is a cloud-native relational engine replicating six data copies across three AZs.

## The idea
**Amazon Aurora** is AWS's proprietary cloud-native relational database engine. Designed specifically to exploit cloud infrastructure, Aurora delivers up to **5x the throughput of standard MySQL** and **3x the throughput of standard PostgreSQL** at one-tenth the cost of commercial engines.

Aurora's revolutionary innovation is its decoupled, distributed storage architecture:
- **Decoupled Compute and Storage:** Compute nodes (which execute SQL and query plans) are completely separated from the storage layer. Compute can scale independently of storage.
- **6-Way Replication Across 3 AZs:** Aurora replicates your data across **three Availability Zones with two copies in each zone (6 copies total)**.
- **Quorum-Based Consistency:** Aurora uses quorum models:
  - Writes require 4 out of 6 storage copies to acknowledge commit.
  - Reads require 3 out of 6 copies.
  - The database survives losing an entire Availability Zone plus an additional storage node without losing write availability, and survives losing two complete AZs without losing read availability.
- **Fast Auto-Expanding Storage:** Storage automatically grows in 10 GB increments up to 128 TB as data expands, with zero pre-provisioning required.
- **Sub-10ms Replica Lag:** Replicas share the same underlying distributed storage volume, eliminating the need to replay binary transaction logs.

## See it
```bash
# Create an Amazon Aurora PostgreSQL cluster
aws rds create-db-cluster \
  --db-cluster-identifier "aurora-prod-cluster" \
  --engine aurora-postgresql \
  --engine-version 16.1 \
  --master-username "clusteradmin" \
  --master-user-password "SecurePass2026!xyz" \
  --db-subnet-group-name "private-db-group"

# Add a compute instance to the Aurora cluster
aws rds create-db-instance \
  --db-instance-identifier "aurora-writer-node" \
  --db-cluster-identifier "aurora-prod-cluster" \
  --db-instance-class db.r6g.large \
  --engine aurora-postgresql
```

> **Tip:** Aurora provides two cluster endpoints: the **Cluster Endpoint** (always points to the current read/write primary writer instance) and the **Reader Endpoint** (automatically load-balances read traffic across all available reader replicas).

## Go deeper
**Amazon Aurora Serverless v2** scales compute capacity instantly in fractions of a second in response to application traffic. It adjusts capacity in fine-grained units called Aurora Capacity Units (ACUs), scaling up during peak traffic spikes and scaling back down during idle periods to eliminate idle database waste.

When scaling relational databases, database connection pooling is critical. AWS Lambda and serverless microservices can easily exhaust database connection limits during traffic spikes. Deploying Amazon RDS Proxy between applications and your database preserves connection pools, maintains query performance, and reduces database failover times by up to 66% during Multi-AZ failovers.

## Watch out
- Pointing write queries at the Aurora Reader Endpoint; reader endpoints are strictly read-only.
- Aurora is more expensive than standard micro RDS instances for small dev/test workloads; evaluate t4g RDS for lightweight development.

## Remember
- Amazon Aurora decouples compute nodes from an underlying distributed storage volume.
- Aurora maintains six copies of data across three Availability Zones with quorum-based consistency.
- Aurora provides unified Cluster (writer) and Reader (load-balanced) connection endpoints.
