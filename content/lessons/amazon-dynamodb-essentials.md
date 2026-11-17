---
slug: amazon-dynamodb-essentials
title: "Amazon DynamoDB Essentials"
topic: databases
kind: concept
summary: "Build scalable NoSQL document and key-value applications with single-digit millisecond latency."
tags: ['dynamodb', 'nosql', 'key-value', 'single-digit-ms']
related: ['choosing-rds-vs-dynamodb', 'managed-databases-overview', 'serverless-computing-principles']
---

> **In one line:** Amazon DynamoDB is a fully managed, serverless NoSQL database delivering single-digit millisecond latency at any scale.

## The idea
**Amazon DynamoDB** is a fully managed, serverless, key-value and document NoSQL database designed for internet-scale applications. It delivers consistent, predictable **single-digit millisecond latency** whether storing 100 items or 100 billion items.

Core DynamoDB characteristics:
- **Serverless & Fully Managed:** You never provision, patch, or manage servers, operating systems, or hypervisors. AWS automatically partitions and spreads your data across SSD storage clusters in three Availability Zones.
- **Data Model:** A DynamoDB database consists of **Tables**, **Items** (records/rows), and **Attributes** (fields/columns). Items can have different attributes (schemaless), with a maximum item size of 400 KB.
- **Primary Keys:**
  - **Partition Key (HASH):** A single attribute used by an internal hash function to determine physical storage partition placement.
  - **Composite Primary Key (Partition Key + Sort Key):** Organizes items with the same partition key physically together, sorted in order by the sort key (RANGE). Allows querying ranges of data (e.g. all orders for a CustomerID sorted by OrderDate).
- **Capacity Modes:**
  - **On-Demand:** Pay-per-request pricing that automatically accommodates instant traffic spikes with zero capacity planning.
  - **Provisioned:** Define explicit Read Capacity Units (RCUs) and Write Capacity Units (WCUs) with optional Auto Scaling for predictable, steady traffic.

## See it
```bash
# Create a DynamoDB table with on-demand capacity and composite primary key
aws dynamodb create-table \
  --table-name CustomerOrders \
  --attribute-definitions \
      AttributeName=CustomerId,AttributeType=S \
      AttributeName=OrderId,AttributeType=S \
  --key-schema \
      AttributeName=CustomerId,KeyType=HASH \
      AttributeName=OrderId,KeyType=RANGE \
  --billing-mode PAY_PER_REQUEST

# Insert an item into the table
aws dynamodb put-item \
  --table-name CustomerOrders \
  --item '{"CustomerId": {"S": "cust_1001"}, "OrderId": {"S": "ord_9901"}, "Amount": {"N": "149.50"}, "Status": {"S": "Shipped"}}'
```

> **Tip:** For multi-attribute access patterns without known sort keys, use Global Secondary Indexes (GSIs) with sparse projection to avoid expensive full-table Scan operations.

## Go deeper
**DynamoDB Accelerator (DAX)** is a fully managed, highly available in-memory cache developed specifically for DynamoDB. DAX reduces read response times from single-digit milliseconds down to **microseconds**, handling millions of requests per second with zero application query rewriting.

When scaling relational databases, database connection pooling is critical. AWS Lambda and serverless microservices can easily exhaust database connection limits during traffic spikes. Deploying Amazon RDS Proxy between applications and your database preserves connection pools, maintains query performance, and reduces database failover times by up to 66% during Multi-AZ failovers.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Using Scan operations in production; Scan reads every single item in the entire table, consuming massive capacity and causing slow queries. Always use Query with partition keys.
- Choosing a low-cardinality partition key (e.g. Status=Active); this creates "hot partitions" where a single storage partition is overwhelmed while others sit idle.

## Remember
- Amazon DynamoDB delivers consistent single-digit millisecond latency at any operational scale.
- Primary keys consist of a Partition Key or a composite Partition Key plus Sort Key.
- Query operations targeting partition keys are efficient and fast; full table Scans should be avoided.
