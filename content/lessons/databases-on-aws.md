---
slug: databases-on-aws
title: "Databases on AWS"
topic: relational-databases
kind: concept
summary: "Where the café's orders should live: a managed database or your own on EC2, relational or NoSQL, and the AWS database services in one map."
goal: "Compare a managed database with one you run on EC2, tell relational from NoSQL, place RDS, Aurora, DynamoDB and ElastiCache, and pick one for the café."
requires: [shared-responsibility-model, ec2-instances]
aliases: [managed-databases-overview]
tags: [databases, rds, aurora, dynamodb, elasticache, nosql]
related: [amazon-rds-for-postgresql, amazon-aurora, amazon-dynamodb, shared-responsibility-model]
---
## Why you need it

> **Key idea:** the café's **orders** must outlive any single server, so they belong in a **database**.

The café API from lesson 6.2 keeps its menu in a JavaScript array. That's fine for a menu that
changes twice a year, but orders arrive all day, several servers will soon serve them (chapter 7),
and an instance can be terminated at any moment. Orders need a place that every server shares and
that keeps them safe: a database.

AWS offers many databases. This lesson answers two questions before chapter 10 builds anything:
who runs the database, and what kind of database it is.

## Managed or your own

> **Key idea:** a **managed** database moves patching, backups and failover from the café to **AWS**.

You could install PostgreSQL on an EC2 instance yourself, with user data like lesson 6.2's. Then,
following the shared responsibility model from lesson 4.1, everything above the hardware is
yours: the operating system, the database software, its updates, backups, a standby server for
when the instance fails, and the storage that grows.

With **Amazon RDS** (Relational Database Service), AWS runs the database for you. The RDS docs list
what it manages: backups, software patching, automatic failure detection and recovery. You still
choose the size, decide who may connect, and own the data and the schema.

| Task | PostgreSQL on EC2 | Amazon RDS |
|---|---|---|
| Install and patch the OS and database | You | AWS |
| Backups and restores | You, with your own scripts | Automated; you choose how long to keep them |
| A standby in another zone | You build replication | A setting (lesson 10.3) |
| Tables, queries, users, who connects | You | You |

AWS's RDS guide recommends RDS as the default choice for most relational databases, and names the
risk of the EC2 route: updating the operating system or database by hand can cause downtime by
mistake. Running your own still makes sense when you need something RDS doesn't allow, such as
full control of the operating system.

> **You might think:** "A managed database is just PostgreSQL on a server that AWS rents me."
>
> **Actually:** you never get the server. There's no SSH and no operating system to sign in to:
> you connect only through the database's own port, and RDS does the rest. That's the point, and
> also the limit.

## Relational or NoSQL

> **Key idea:** **relational** databases keep data in **tables** linked by keys; **NoSQL** databases trade that for other shapes and scale.

A **relational database** stores rows in tables with fixed columns, links tables with keys, and is
queried with **SQL**. An order row can point to a menu item row, and a single **transaction** can
save an order and update stock together, or do neither. The café already thinks in these terms:
orders, items, tables.

**NoSQL** is a name for every database that isn't built that way. AWS's overview of its database
services sorts them by the shape of the data:

| Shape | Good for | Service |
|---|---|---|
| Relational | Orders, accounts, most business apps | RDS, Aurora |
| Key-value | Huge traffic looked up by key | DynamoDB |
| In-memory | Caches, sessions | ElastiCache, MemoryDB |
| Document | JSON documents, catalogs | DocumentDB |
| Wide column | Apache Cassandra workloads | Keyspaces |
| Graph | Highly connected data, such as fraud detection | Neptune |
| Time series | Readings over time, such as from sensors | Timestream |

You don't need to learn them all. Two come back later in this course: **DynamoDB** (chapter 15),
a key-value and document database with no server to size, and **ElastiCache**, an in-memory store
that sits in front of a database to answer repeated reads faster.

## The relational services

> **Key idea:** **RDS** runs familiar engines; **Aurora** is AWS's own engine, compatible with MySQL and PostgreSQL.

Amazon RDS runs six database **engines**, the actual database software: IBM Db2, MariaDB,
Microsoft SQL Server, MySQL, Oracle Database and PostgreSQL. Each database server you create is a
**DB instance**: an engine running on a **DB instance class** (CPU and memory, much like an EC2
instance type) with storage attached.

**Amazon Aurora** is part of the same service and console, but its engine is built by AWS. It's
compatible with MySQL and PostgreSQL, so the same drivers and SQL work, and it stores data in its
own distributed storage layer. Lesson 10.4 explains when that's worth it.

## What the café picks

> **Key idea:** the café uses **RDS for PostgreSQL**: relational, managed, small, and portable.

The café's choice follows from its needs:

- **Relational**, because orders, items and tables are related and must be saved together.
- **Managed**, because nobody at the café wants to patch a database server.
- **PostgreSQL**, a widely used open-source engine that runs the same on a laptop, on RDS and on
  Aurora, so nothing locks the café in.
- **RDS rather than Aurora** for now: one small DB instance is the simplest thing that works for
  the café's tiny traffic, and the free plan includes the small `db.t3.micro` and `db.t4g.micro`
  classes. Lesson 10.4 shows when Aurora would be the better choice.

Lesson 10.2 creates the database, a DB instance named `cafe-db`; lesson 10.3 makes it survive a
zone failure and a bad delete.

## Common mistakes

- **Running a database on EC2 "because it's cheaper".** Count the hours spent on patches, backups
  and failover; RDS includes them.
- **Choosing NoSQL because it sounds modern.** Data with relations and transactions fits a
  relational database.
- **Keeping data on the instance that runs the app.** Instances are replaceable; data isn't.
- **Expecting SSH into RDS.** You connect to the database port only.

## Recap

- A managed database moves patching, backups and failover to AWS; you keep the schema, the data and
  access.
- AWS recommends RDS over running your own database on EC2 for most relational workloads.
- Relational databases use tables, keys, SQL and transactions; NoSQL services trade those for other
  data shapes.
- RDS runs six engines on DB instances; Aurora is AWS's MySQL- and PostgreSQL-compatible engine.
- The café uses RDS for PostgreSQL.

**You now know which database the café needs and why.** Next, lesson 10.2 creates it: an RDS for
PostgreSQL DB instance that only the café API can reach.
