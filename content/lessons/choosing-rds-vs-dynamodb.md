---
slug: choosing-rds-vs-dynamodb
title: "Choosing Between RDS and DynamoDB"
topic: databases
kind: pattern
summary: "Select between relational ACID SQL schemas and high-throughput access-pattern-driven NoSQL."
tags: ['database-selection', 'rds', 'dynamodb', 'architecture']
related: ['amazon-rds-architecture', 'amazon-dynamodb-essentials', 'amazon-aurora-storage']
---

> **In one line:** Choose RDS for complex SQL queries and relational models; choose DynamoDB for hyper-scale access-pattern workloads.

## The idea
Selecting the right database is one of the most critical cloud architectural decisions. Do not choose by "newness" or popularity; choose strictly based on your **data structure, query access patterns, and scaling demands**:

- **Choose Amazon RDS (or Aurora) when:**
  - Your data requires a **relational model** with complex SQL queries, multi-table `JOIN` operations, and complex aggregations.
  - You require strict ACID transaction guarantees across normalized relational schemas.
  - Your application is migrating an existing legacy application built for PostgreSQL, MySQL, SQL Server, or Oracle.
  - Query access patterns are unpredictable, dynamic, or ad-hoc (e.g. business intelligence analysts writing arbitrary SQL).
- **Choose Amazon DynamoDB when:**
  - You need massive horizontal scale with **predictable single-digit millisecond latency** at millions of requests per second.
  - Data access patterns are known and well-defined upfront (e.g. mobile app profiles, gaming leaderboards, shopping carts).
  - Your data model is key-value or document-oriented without complex cross-table relational joins.
  - You require a truly **serverless architecture** with zero server maintenance, zero connection pooling concerns, and automatic scaling.

## See it
| Decision Factor | Amazon RDS / Aurora | Amazon DynamoDB |
|---|---|---|
| Data Model | Relational tables, strict schemas, foreign keys | Schemaless key-value / document |
| Query Language | Standard SQL (`SELECT`, `JOIN`, `GROUP BY`) | Key-based API (`GetItem`, `Query`, `PutItem`) |
| Scaling Dimension | Vertical instance sizing + Read Replicas | Seamless horizontal partitioning across clusters |
| Maximum Scale | High (thousands of transactions per second) | Hyper-scale (millions of requests per second) |
| Latency | Single to double-digit milliseconds (5–20 ms) | Predictable single-digit milliseconds (< 10 ms) |
| Connection Model | TCP socket connections (requires pooling) | Stateless HTTPS REST API calls |

```bash
# Fast key lookup in DynamoDB: direct point lookup by primary key
aws dynamodb get-item \
  --table-name CustomerOrders \
  --key '{"CustomerId": {"S": "cust_1001"}, "OrderId": {"S": "ord_9901"}}'
```

## Go deeper
Modern cloud architectures frequently adopt **Polyglot Persistence**: using multiple specialized database technologies within the same system. For example, an e-commerce platform stores user shopping carts and active sessions in DynamoDB, financial ledgers and billing records in Amazon RDS, and product catalog search indexes in Amazon OpenSearch.

When scaling relational databases, database connection pooling is critical. AWS Lambda and serverless microservices can easily exhaust database connection limits during traffic spikes. Deploying Amazon RDS Proxy between applications and your database preserves connection pools, maintains query performance, and reduces database failover times by up to 66% during Multi-AZ failovers.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Attempting to perform relational SQL joins in DynamoDB; joining tables requires client-side application logic and multiple round-trip queries.
- Exhausting RDS database connection pools from serverless AWS Lambda functions; use Amazon RDS Proxy to pool connections.

## Remember
- Choose RDS for normalized relational schemas, multi-table joins, and complex ad-hoc SQL queries.
- Choose DynamoDB for serverless architectures, massive throughput, and known access-pattern queries.
- Polyglot persistence combines specialized databases for different components of the same application.
