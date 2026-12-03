---
slug: rds-availability-and-backups
title: "RDS availability and backups"
topic: relational-databases
kind: concept
summary: "Keep the café's orders through a failed zone and a bad DELETE: Multi-AZ standbys, read replicas, automated backups, point-in-time restore and snapshots."
goal: "Explain Multi-AZ failover, tell a standby from a read replica, describe automated backups and point-in-time restore, and choose snapshots for planned changes."
requires: [amazon-rds-for-postgresql, availability-zones]
api: ["aws rds modify-db-instance --multi-az", "aws rds create-db-snapshot", "restore-db-instance-to-point-in-time"]
aliases: [rds-multi-az-vs-read-replicas]
tags: [rds, multi-az, read-replicas, backups, point-in-time-restore, snapshots]
related: [amazon-rds-for-postgresql, amazon-aurora, availability-zones, backups-and-recovery-objectives]
---
## Why you need it

> **Key idea:** two different things go wrong: the **server fails**, or the **data is damaged**. Each needs its own answer.

`cafe-db` from lesson 10.2 is a single DB instance in a single Availability Zone. Two bad days are
waiting for it:

- **The zone has a problem** (lesson 3.2), and the database is unreachable at lunchtime.
- **A mistake in the data.** A new admin page runs `DELETE FROM orders` without a `WHERE`, and the
  morning's orders are gone.

A second copy of the database helps with the first, but not the second: a copy that follows every
change also deletes every row. This lesson covers both: copies for availability, backups for
recovery.

## Multi-AZ: a standby in another zone

> **Key idea:** a **Multi-AZ** DB instance keeps a **synchronous standby** in another zone and **fails over** to it automatically.

In a **Multi-AZ DB instance deployment**, RDS creates a **standby replica** in a different
Availability Zone and replicates every write to it **synchronously**: a write isn't finished until
both copies have it. If the primary fails, RDS **fails over**: it switches to the standby and
changes the DNS record of the instance's endpoint to point there.

```sequence
@steps
actor a: Café API | uses the endpoint @neutral
actor p: Primary | eu-west-1a @primary
actor s: Standby | eu-west-1b @blue
a -> p: INSERT order
p -> s: same write, synchronously
note p: zone problem: primary unreachable
= RDS promotes the standby and moves the DNS name.
a -> s: reconnect to the same endpoint
```

RDS's docs say failovers typically take 60–120 seconds, longer with large transactions. Open
connections break, so the API must reconnect; it keeps using the same endpoint name. Synchronous
writes add a little latency to each commit.

Turning it on is one setting on the existing instance:

```bash
aws rds modify-db-instance --db-instance-identifier cafe-db \
  --multi-az --apply-immediately
```

> **You might think:** "With a standby, I can send read queries there too."
>
> **Actually:** the standby of a Multi-AZ DB instance can't serve any traffic. It exists only to
> take over. For reads, use a read replica, or a **Multi-AZ DB cluster**, a different deployment
> with a writer and two *readable* standbys in three zones.

You pay for the standby as well. The café keeps a single instance while it learns, and lesson
13.3 discusses when to turn Multi-AZ on.

## Read replicas: copies for reading

> **Key idea:** a **read replica** is a **read-only** copy updated **asynchronously**; it scales reads and can be **promoted**.

A **read replica** is a separate DB instance that accepts only read-only connections. RDS copies
changes from the primary to it **asynchronously**: a write finishes on the primary first and
reaches the replica a moment later, so a replica can lag slightly behind.

- **Scaling reads.** The café's sales report could read from a replica, leaving the primary free
  for orders.
- **Another Region.** A cross-Region read replica keeps a copy far away.
- **Disaster recovery.** You can **promote** a replica to a standalone DB instance if the primary
  is lost.

RDS doesn't add or remove replicas by itself, and each replica is billed like any DB instance.
One catch for the café: the RDS docs say you can't create a read replica of a DB instance whose
master password RDS manages in Secrets Manager (lesson 13.1), which is how lesson 10.2 created
`cafe-db`.

| | Standby | Read replica |
|---|---|---|
| Purpose | Staying up | More reads, copies elsewhere |
| Copying | Synchronous | Asynchronous |
| Serves reads | No | Yes |
| Takes over | On its own | When you promote it |

## Backups and point-in-time restore

> **Key idea:** **automated backups** let RDS rebuild the database **as it was at any second** in the retention period, as a **new** DB instance.

**Automated backups** combine a daily snapshot of the storage, taken in a **backup window**, with
the database's transaction logs, which RDS uploads to S3 every five minutes. Together they allow a
**point-in-time restore**: a new DB instance with the data as it was at a moment you choose, up to
the **latest restorable time**, usually a few minutes ago.

The **retention period** is 0 to 35 days. The CLI's default is 1 day and the console's is 7; `0`
turns automated backups off, which you shouldn't do. Lesson 10.2 set 7.

Back to the deleted orders. The `DELETE` ran at 09:15 UTC, so restore to just before it:

```bash
aws rds restore-db-instance-to-point-in-time \
  --source-db-instance-identifier cafe-db \
  --target-db-instance-identifier cafe-db-0914 \
  --restore-time 2026-12-03T09:14:00Z \
  --vpc-security-group-ids "$DBSG" --no-publicly-accessible
```

A restore never overwrites `cafe-db`. You get `cafe-db-0914` beside it, and you either copy the
lost rows back or point the API at the new instance. Name the security group as above: otherwise
RDS's docs say the restored instance can get the VPC's default security group, and it gets the
default parameter group too.

## Snapshots

> **Key idea:** a **manual snapshot** is a backup you take yourself, and it stays **until you delete it**.

Before a risky change, such as a new version of the API that alters the `orders` table, take a
**DB snapshot**:

```bash
aws rds create-db-snapshot \
  --db-instance-identifier cafe-db \
  --db-snapshot-identifier cafe-db-before-v2
```

Manual snapshots don't follow the retention period: they don't expire. They also survive deleting
the DB instance, while automated backups are deleted with it unless you choose to keep them. RDS
includes backup storage up to the size of your provisioned database storage in each Region;
beyond that, snapshots are charged.

## Common mistakes

- **Treating Multi-AZ as a backup.** A `DELETE` reaches the standby immediately.
- **Sending reads to a Multi-AZ standby.** It serves no traffic; use a read replica.
- **Expecting a restore to repair the original.** It always creates a new DB instance.
- **Setting retention to 0 to save money.** Point-in-time restore disappears with it.
- **Deleting an instance without a final snapshot** when you might need the data again.

## Recap

- Multi-AZ keeps a synchronous standby in another zone and fails over automatically, typically in
  60–120 seconds; the standby serves no reads.
- Read replicas are read-only, asynchronous copies for scaling reads, other Regions and promotion.
- Automated backups (0–35 days) allow point-in-time restore to a new DB instance.
- Manual snapshots are for planned changes and stay until you delete them.
- Copies protect against failures; backups protect against mistakes.

**You now know how to keep the café's orders through a failure or a mistake.** Next, lesson 10.4
looks at Amazon Aurora, where storage itself is spread across three zones.
