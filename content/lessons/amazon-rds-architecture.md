---
slug: amazon-rds-architecture
title: "Amazon RDS Architecture"
topic: databases
kind: concept
summary: "Provision relational database engines (PostgreSQL, MySQL, MariaDB, SQL Server) without managing the OS."
tags: ['rds', 'relational', 'postgresql', 'mysql']
related: ['rds-multi-az-vs-read-replicas', 'amazon-aurora-storage', 'choosing-rds-vs-dynamodb']
---

> **In one line:** Amazon RDS delivers managed relational databases across six popular engines with automated backups and maintenance.

## The idea
**Amazon Relational Database Service (Amazon RDS)** makes it easy to set up, operate, and scale relational databases in the cloud. It provides cost-efficient, resizable capacity while automating time-consuming administrative tasks.

Supported relational engines:
- **PostgreSQL:** Advanced open-source object-relational database.
- **MySQL:** Widely used open-source web application database.
- **MariaDB:** Community-driven MySQL drop-in fork.
- **Oracle:** Enterprise commercial database (supports License Included and Bring Your Own License).
- **Microsoft SQL Server:** Enterprise commercial relational database with native Windows integration.
- **Amazon Aurora:** AWS's cloud-native high-performance database compatible with MySQL and PostgreSQL.

RDS architecture components:
- **DB Subnet Group:** A collection of subnets spanning at least two Availability Zones in a VPC. RDS uses this to place primary and standby instances.
- **Parameter Groups:** Custom database engine configurations (e.g. `max_connections`, `shared_buffers`) applied to instances.
- **Option Groups:** Enables engine-specific features such as Oracle Native Network Encryption or SQL Server Transparent Data Encryption (TDE).

## See it
```bash
# Create a DB Subnet Group across private subnets
aws rds create-db-subnet-group \
  --db-subnet-group-name "private-db-group" \
  --db-subnet-group-description "Private subnets for production databases" \
  --subnet-ids subnet-private1a-id subnet-private1b-id

# Launch a managed PostgreSQL 16 database instance
aws rds create-db-instance \
  --db-instance-identifier "prod-customer-db" \
  --db-instance-class db.t4g.medium \
  --engine postgres \
  --engine-version 16.2 \
  --master-username "dbadmin" \
  --master-user-password "ComplexP@ssw0rd2026!" \
  --allocated-storage 50 \
  --storage-type gp3 \
  --db-subnet-group-name "private-db-group" \
  --no-publicly-accessible \
  --backup-retention-period 14
```

> **Tip:** Deploy Amazon RDS Proxy in front of your database when connecting from serverless environments like AWS Lambda to prevent connection pool exhaustion.

## Go deeper
Amazon RDS Multi-AZ deployments place a primary database in one AZ and a synchronous physical standby in another. The storage subsystem writes to both volumes simultaneously. If the primary host suffers an outage, RDS automatically alters the DNS CNAME record to point client connections to the standby.

When scaling relational databases, database connection pooling is critical. AWS Lambda and serverless microservices can easily exhaust database connection limits during traffic spikes. Deploying Amazon RDS Proxy between applications and your database preserves connection pools, maintains query performance, and reduces database failover times by up to 66% during Multi-AZ failovers.

## Watch out
- Setting PubliclyAccessible=true places the database directly on the internet; always deploy databases inside private subnets.
- Modifying parameter groups with static parameters requires an explicit manual instance reboot before changes take effect.

## Remember
- Amazon RDS supports six relational engines including PostgreSQL, MySQL, and Aurora.
- DB Subnet Groups must span at least two Availability Zones to enable Multi-AZ capabilities.
- Storage types include General Purpose gp3 and Provisioned IOPS io2 for demanding transactional workloads.
