---
slug: amazon-dynamodb
title: "Amazon DynamoDB"
topic: amazon-dynamodb
kind: concept
summary: "A database with no servers: tables, items and keys, on-demand capacity, designing from the questions you'll ask, and when the café picks DynamoDB over RDS."
goal: "Explain tables, items, partition and sort keys, compare the capacity modes, design a table from access patterns, and choose between DynamoDB and RDS."
requires: [databases-on-aws]
aliases: [amazon-dynamodb-essentials, choosing-rds-vs-dynamodb]
tags: [dynamodb, nosql, partition-key, capacity, data-modeling]
related: [dynamodb-tables, databases-on-aws, amazon-rds-for-postgresql, aws-lambda]
---
## Why you need it

> **Key idea:** some data is always looked up **the same way**, and a **key-value** database answers those lookups fast at **any scale**.

The café is starting a loyalty card: every coffee earns a stamp, and ten stamps earn a free one.
The till asks the same few questions all day: "how many stamps does this customer have?", "add one
stamp", "show their recent visits". It never needs a report joining loyalty data to orders.

The orders live in PostgreSQL on RDS (chapter 10), and they could hold the stamps too. But RDS is an
instance the café sizes, patches and pays for by the hour. **Amazon DynamoDB** is a serverless
NoSQL database: no instances, no versions to upgrade, and data stored across three Availability
Zones by default. AWS describes its performance as single-digit milliseconds at any scale.

## Tables, items and attributes

> **Key idea:** a **table** holds **items**; each item is a set of **attributes**, and only the **key** is fixed.

| DynamoDB | Like in PostgreSQL | The café's |
|---|---|---|
| Table | Table | `cafe-loyalty` |
| Item | Row | One customer's card |
| Attribute | Column | `stamps`, `email` |

The big difference: apart from the **primary key**, a table is **schemaless**. You don't declare
the other attributes or their types in advance, and two items in the same table can have different
attributes. An item can be up to 400 KB, attribute names included.

## Partition keys and sort keys

> **Key idea:** the **partition key** decides **where** an item is stored; an optional **sort key** orders items that share it.

Every table has a primary key of one of two kinds:

- A **partition key** alone. DynamoDB passes its value through an internal hash function to choose
  the **partition** (a slice of storage) that holds the item. Each item needs a unique value.
- A **partition key and a sort key** together. Items with the same partition key are stored
  together, sorted by the sort key, and the pair must be unique.

The café uses both. The partition key `customerId` groups everything about one customer; the sort
key `entry` tells their items apart:

```text
customerId  entry                          other attributes
c-1042      card                           email, stamps = 7
c-1042      visit#2026-12-02T08:10:00Z     drink = latte
c-1042      visit#2026-12-03T08:15:00Z     drink = flat white
```

Because items with one partition key are stored in order, "all visits of `c-1042`, newest first" is
one fast **query**. A query always names one partition key value; reading a whole table is a
**scan**, which grows slower and more expensive with the table.

## Designing from access patterns

> **Key idea:** in a relational database you design the **data** first; in DynamoDB you design for the **questions**.

DynamoDB's own design guide puts it this way: for a relational database you can create a normalized
model without thinking about **access patterns**; for DynamoDB you shouldn't start designing until
you know the questions the app will ask. DynamoDB has no joins, so data that's read together is
stored together.

The café lists its questions first, then checks each against the key:

| Question | How the table answers |
|---|---|
| Stamps on a card | Get `card` for the customer |
| Add a stamp | Update `card`, add 1 |
| Recent visits | Query entries starting with `visit#` |
| Card for an e-mail | A second index on `email` |

The last question doesn't use the primary key at all. For that, a **global secondary index** (GSI)
keeps a copy of chosen attributes under a different key, here `email`. DynamoDB updates indexes for
you, a moment after each write. Lesson 15.2 builds all of this.

## Capacity modes

> **Key idea:** **on-demand** charges per request and scales by itself; **provisioned** charges per hour for the capacity you set.

- **On-demand** charges for each read and write and scales automatically. AWS calls it the default
  and recommended mode for most workloads, and it suits a café whose traffic swings between rush
  hour and closing time.
- **Provisioned** charges by the hour for the reads and writes per second you reserve, used or
  not. It suits steady, predictable traffic, usually with auto scaling.

You can switch a table between the two later.

## Consistency

> **Key idea:** reads are **eventually consistent** by default; ask for **strongly consistent** reads when you must see the latest write.

DynamoDB's default read may miss a write made a moment ago; read again shortly and it's there.
Such **eventually consistent** reads cost half as much. Setting `ConsistentRead` on a get or query
returns the latest data. Global secondary indexes support eventually consistent reads only.

> **You might think:** "NoSQL means no consistency and no transactions."
>
> **Actually:** DynamoDB offers strongly consistent reads on tables, conditional writes that refuse
> to change an item unless a condition holds, and transactions across several items. What it
> doesn't offer is joins and ad-hoc queries on any column.

## DynamoDB or RDS

> **Key idea:** choose **DynamoDB** for known lookups at any scale, **RDS** for flexible queries and joins.

- **Orders** stay in PostgreSQL: the owner's reports join orders, items and days, and new questions
  come up every month.
- **Loyalty stamps** go to DynamoDB: a handful of known lookups by customer, many times a day,
  with no server to run.

Using both is normal. Each one does the job it's built for.

## Common mistakes

- **Designing tables like relational tables.** Start from the access patterns, not the entities.
- **Scanning instead of querying.** A scan reads the whole table and gets slower as it grows.
- **A partition key with few values,** such as `"open"` or `"closed"`. Most traffic lands on a few
  partitions.
- **Expecting a GSI to show a write immediately.** Index updates are eventually consistent.

## Recap

- DynamoDB is a serverless NoSQL database; tables hold items, and only the primary key is fixed.
- The partition key picks the storage partition; a sort key orders items that share it.
- Design from the questions the app asks; add a global secondary index for other keys.
- On-demand capacity charges per request; provisioned charges per hour for capacity you set.
- Reads are eventually consistent unless you ask for strong consistency.

**You now know when and how the café uses DynamoDB.** Next, lesson 15.2 builds the loyalty table.
