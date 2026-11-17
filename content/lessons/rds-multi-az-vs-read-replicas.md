---
slug: rds-multi-az-vs-read-replicas
title: "RDS Multi-AZ vs Read Replicas"
topic: databases
kind: concept
summary: "Differentiate synchronous Multi-AZ standby for failover from asynchronous read replicas for read scaling."
tags: ['multi-az', 'read-replicas', 'rds', 'failover']
related: ['amazon-rds-architecture', 'amazon-aurora-storage', 'ha-fault-tolerance-redundancy']
---

> **In one line:** Multi-AZ provides synchronous standby failover for availability; Read Replicas provide asynchronous scaling for read queries.

## The idea
One of the most frequently tested concepts in AWS architecture is the strict technical distinction between **RDS Multi-AZ Deployments** and **RDS Read Replicas**:

- **Multi-AZ Deployment (High Availability & Disaster Recovery):**
  - **Purpose:** Availability and fault tolerance. Not for read scaling.
  - **Replication Type:** **Synchronous** block-level physical storage replication. A write transaction is acknowledged to the application only after it commits on both primary and standby storage.
  - **Standby State:** The standby instance is completely passive. It has no distinct DNS endpoint and **cannot accept read queries**.
  - **Failover:** 100% automated. If the primary crashes, RDS flips the DNS endpoint to the standby in 60 to 120 seconds with zero data loss.
- **Read Replicas (Performance & Read Scaling):**
  - **Purpose:** Scaling read-heavy workloads (e.g. reporting dashboards, search queries).
  - **Replication Type:** **Asynchronous** logical replication. Writes to the primary return immediately; changes replicate to replicas with a slight delay (**Replication Lag**).
  - **Replica State:** Active and readable. Each replica has its own unique DNS endpoint. You can deploy up to 15 read replicas per primary.
  - **Can Be Promoted:** A read replica can be manually or programmatically promoted to an independent standalone read/write database.

## See it
| Feature | RDS Multi-AZ Standby | RDS Read Replica |
|---|---|---|
| Primary Focus | High Availability & automated failover | Scalability for read-intensive workloads |
| Replication Mechanism | Synchronous (zero data loss) | Asynchronous (subject to replication lag) |
| Can Accept Read Queries? | **No** (passive standby) | **Yes** (active read endpoint) |
| Automated Failover? | **Yes** (automatic DNS failover) | **No** (requires manual promotion) |
| Cross-Region Support? | Same Region only | Same Region OR Cross-Region |
| Quantity Limit | Exactly 1 standby instance | Up to 15 read replicas |

```bash
# Create a read replica of your production database for reporting queries
aws rds create-db-instance-read-replica \
  --db-instance-identifier "prod-reporting-replica" \
  --source-db-instance-identifier "prod-customer-db" \
  --db-instance-class db.t4g.medium
```

## Go deeper
Combining both patterns delivers enterprise-grade architecture: deploy your primary database with Multi-AZ enabled for local high availability, and create Read Replicas in secondary Regions for disaster recovery read scaling.

When scaling relational databases, database connection pooling is critical. AWS Lambda and serverless microservices can easily exhaust database connection limits during traffic spikes. Deploying Amazon RDS Proxy between applications and your database preserves connection pools, maintains query performance, and reduces database failover times by up to 66% during Multi-AZ failovers.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Sending analytical read traffic to a Multi-AZ standby; the standby has no reachable DNS endpoint and accepts zero connections.
- Assuming Read Replicas have zero data loss during failover; because replication is asynchronous, replication lag can drop uncommitted transactions.

## Remember
- Multi-AZ uses synchronous replication to a passive standby strictly for high availability failover.
- Read Replicas use asynchronous replication to active endpoints strictly for read scaling.
- Multi-AZ standby cannot process read queries; read replicas can process reads and be promoted.
