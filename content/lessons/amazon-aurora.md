---
slug: amazon-aurora
title: "Amazon Aurora"
topic: relational-databases
kind: concept
summary: "AWS's own MySQL- and PostgreSQL-compatible engine: storage copied across three zones, replicas that share it, Serverless v2, and when the café would move."
goal: "Explain Aurora's cluster volume and replicas, its endpoints and failover, Serverless v2 capacity, Global Database and Aurora DSQL, and when Aurora beats RDS."
requires: [rds-availability-and-backups]
aliases: [amazon-aurora-storage]
tags: [aurora, postgresql, serverless, databases, high-availability]
related: [rds-availability-and-backups, databases-on-aws, amazon-rds-for-postgresql, high-availability]
---
## Why you need it

> **Key idea:** **Aurora** keeps the same SQL and drivers but changes **where the data lives**: in storage shared by the whole cluster.

`cafe-db` is fine for one café. Suppose the café becomes a chain: orders from twenty shops, a sales
dashboard that reads all day, and lunchtime peaks that dwarf the night. With RDS, every read
replica keeps its own full copy of the data, and a Multi-AZ failover takes a minute or two (lesson
10.3).

**Amazon Aurora** is AWS's answer for that size. It's a relational engine built by AWS, compatible
with **MySQL** and **PostgreSQL**: the café's `db.js`, its SQL and `psql` would all work unchanged
against **Aurora PostgreSQL-Compatible Edition**. What changes is underneath.

## The cluster volume

> **Key idea:** Aurora stores data in a **cluster volume** that keeps **six copies** across **three** Availability Zones.

An Aurora **DB cluster** has two parts:

- **DB instances** that run the database engine and answer queries.
- One **cluster volume**: the storage, shared by all the cluster's DB instances.

The cluster volume is spread across three Availability Zones in the Region. Aurora's FAQ describes
how: it divides the volume into 10 GiB segments, and each segment is copied six ways across the
three zones. Aurora is designed to keep accepting writes after losing up to two copies, and reads
after losing up to three. The volume also grows by itself as data grows, so there's no storage
size to choose.

Compare that with RDS: there, each DB instance owns its own storage, and copies happen by
replicating between instances. In Aurora, the copies happen in the storage layer, whether you run
one DB instance or many.

## Writer, readers and endpoints

> **Key idea:** one **writer** and up to fifteen **Aurora Replicas** share the volume; **endpoints** hide which is which.

A cluster has one **primary** (writer) DB instance and can have **Aurora Replicas** (readers).
Because the replicas read the same cluster volume, there's no copying of data to them; AWS's docs
say replica lag is usually much less than 100 milliseconds.

Your code connects to **endpoints**, not instances:

| Endpoint | Points to | The café would use it for |
|---|---|---|
| Cluster endpoint | The current writer | Placing orders |
| Reader endpoint | The Aurora Replicas, spread across them | The sales dashboard |

If the writer fails and a replica exists, Aurora **promotes** a replica to writer, and the cluster
endpoint follows. Aurora's docs say service is typically back in less than 60 seconds, often
less than 30. Without any replica, Aurora recovers the writer in the same zone, which typically
takes less than 10 minutes. So for high availability, AWS recommends at least one replica in
another zone.

> **You might think:** "Aurora is a different database, so the app must be rewritten."
>
> **Actually:** Aurora PostgreSQL speaks the PostgreSQL protocol and SQL. The café would change its
> connection settings, not its code, although a few PostgreSQL features and extensions differ, so
> you test before you move.

## Aurora Serverless v2

> **Key idea:** **Serverless v2** sizes each DB instance **automatically** between a minimum and maximum number of **ACUs**.

Instead of a fixed DB instance class, an **Aurora Serverless v2** DB instance scales its capacity
up and down with the load. Capacity is measured in **Aurora capacity units (ACUs)**; each is about
2 GiB of memory with matching CPU and networking. You set a minimum and a maximum. With a minimum
of 0 ACUs, the cluster scales to zero when nothing is running, and you pay for capacity only while
it's used.

That fits a café: busy at lunch, quiet at night, closed on Sundays. The free plan includes Aurora
PostgreSQL Serverless within small limits, so you could try it with credits.

## Beyond one Region

> **Key idea:** **Global Database** copies a cluster to other Regions; **Aurora DSQL** is a serverless, distributed, PostgreSQL-compatible database.

Two related options exist for much larger needs. You won't use them in this course:

- **Aurora Global Database**: one primary Region takes the writes, and read-only secondary clusters
  in other Regions follow it, for nearby reads and for recovering from a Region failure.
- **Amazon Aurora DSQL**: a serverless, distributed relational database with an active-active
  design across zones and Regions. It's PostgreSQL-compatible, with no instances to manage at all.

## When the café would move

> **Key idea:** move to Aurora for **fast failover**, **many readers** or **spiky load**; stay on RDS while one small instance is enough.

| The café needs | Choose |
|---|---|
| One small database, simplest setup | RDS for PostgreSQL |
| Failover in well under a minute | Aurora with a replica in another zone |
| Many read-heavy clients | Aurora with replicas behind the reader endpoint |
| Busy hours and idle hours | Aurora Serverless v2 |
| Writes from several Regions | Aurora DSQL |

Moving later is straightforward because the engine is compatible. For now, `cafe-db` stays on RDS.

## Common mistakes

- **Choosing Aurora "because it's faster" for a tiny app.** A single small RDS instance is simpler
  and enough.
- **Expecting high availability from a cluster with only a writer.** The storage survives a zone
  failure, but failover needs a replica.
- **Connecting to an instance's own endpoint.** Use the cluster endpoint for writes and the reader
  endpoint for reads, so failovers don't break the app.
- **Assuming every PostgreSQL extension works.** Check Aurora's list before moving.

## Recap

- Aurora is AWS's MySQL- and PostgreSQL-compatible relational engine, run through RDS.
- Its cluster volume keeps six copies of the data across three Availability Zones and grows by
  itself.
- One writer and Aurora Replicas share the volume; the cluster and reader endpoints route
  connections.
- Serverless v2 scales capacity in ACUs between a minimum and a maximum, down to zero.
- Global Database spans Regions; Aurora DSQL is serverless, distributed and PostgreSQL-compatible.

**You now know the relational databases AWS offers and which one the café uses.** Next, chapter 11
builds the café's own network: lesson 11.1 starts with VPCs and subnets.
