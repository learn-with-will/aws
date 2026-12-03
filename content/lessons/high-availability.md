---
slug: high-availability
title: "High availability"
topic: reliability
kind: concept
summary: "Keep the café open when a server or a zone fails: availability in numbers, single points of failure, the Multi-AZ fix for each, and what an SLA promises."
goal: "Explain availability and its nines, tell high availability from fault tolerance, find the café's single points of failure, and read an AWS SLA."
requires: [availability-zones, auto-scaling-groups, rds-availability-and-backups]
aliases: [ha-fault-tolerance-redundancy, multi-az-resilience-patterns]
tags: [reliability, high-availability, multi-az, sla, fault-tolerance]
related: [availability-zones, rds-availability-and-backups, disaster-recovery-strategies, auto-scaling-groups]
---
## Why you need it

> **Key idea:** everything fails eventually; a **reliable** app keeps working **when** it does.

Any piece of hardware fails sooner or later. Disks wear out,
instances are retired, a power problem takes out a data center. The café can't prevent any of
that. What it can decide is whether a failed server means "no orders at lunchtime" or "nobody
noticed".

The Well-Architected Framework calls the main ingredient **resiliency**: the ability of a workload
to recover from infrastructure or service disruptions, get the capacity it needs, and limit the
damage from problems such as a bad configuration. This lesson looks at the most common goal of
resiliency, staying available.

## Availability in numbers

> **Key idea:** **availability** is the share of time the app does its job, often written as a number of **nines**.

AWS defines **availability** as the percentage of time a workload is available for use, meaning it
performs its agreed function successfully when required, measured over a month or a year. People
shorten it to "nines": 99.99 % is "four nines". Every extra nine cuts the allowed downtime by ten.
The Well-Architected Framework gives these examples:

| Availability | Downtime a year | Typical for |
|---|---|---|
| 99 % | 3 days 15 hours | Batch jobs |
| 99.9 % | 8 hours 45 minutes | Internal tools |
| 99.95 % | 4 hours 22 minutes | Online shops, point of sale |
| 99.99 % | 52 minutes | Video delivery |

The café's ordering app is a point-of-sale system, so 99.95 % is a fair target: a few hours a
year, ideally not at lunchtime. AWS advises counting planned maintenance as downtime too:
customers want to order during it.

## High availability and fault tolerance

> **Key idea:** **high availability** recovers **quickly**; **fault tolerance** doesn't **notice**.

Two words describe how an app copes with a failed part:

- **High availability** means the app comes back quickly, with a short interruption allowed. When
  the café's primary database fails, RDS Multi-AZ promotes the standby; orders pause for a minute
  or two (lesson 10.3).
- **Fault tolerance** means the app keeps working with no interruption, because redundant parts are
  already doing the work. Two API instances behind a load balancer are fault tolerant for the loss
  of one: the load balancer simply stops sending it requests.

Both rely on **redundancy**: more than one of everything that matters, in different places. On AWS,
"different places" usually means **different Availability Zones** (lesson 3.2). Zones are far
enough apart that one problem rarely hits two, and close enough for synchronous replication.

> **You might think:** "Two instances make the café highly available."
>
> **Actually:** only if they don't share a fate. Two instances in the same zone go down together
> when the zone does. Redundancy counts only across failure boundaries: instances in two zones, a
> database with a standby in another zone.

## The café's single points of failure

> **Key idea:** a **single point of failure** is any part whose loss stops the app; remove them **one by one**.

A **single point of failure** is a component with no backup: if it fails, the whole app fails. Go
through the café's ordering app from lesson 13.3, part by part:

| Part | Single point? | Fix |
|---|---|---|
| Load balancer | No | An ALB spans at least two zones |
| API | No | Auto Scaling group in two zones (7.3) |
| Database | Yes | Multi-AZ deployment (10.3) |
| NAT gateway | Yes | One per zone, or a regional NAT gateway (11.2) |
| S3 and Lambda | No | Regional services, spread over zones by AWS |
| The Region | Yes | A disaster recovery plan (23.3) |

The NAT gateway is a quiet one: the API keeps serving orders when it fails, but instances can't
read their secret or install packages, so new instances never become healthy. Lessons 24.3–24.4 build
production with Multi-AZ on and list what's still single.

Removing single points of failure costs money: a standby database doubles the database bill. That
is the trade-off the Well-Architected Framework asks you to make on purpose, per environment:
the café's development copy can stay in one zone.

## What an SLA promises

> **Key idea:** an **SLA** promises a percentage and pays **service credits** when it's missed; it doesn't make your app available.

AWS publishes a **service level agreement** (SLA) for each service. The EC2 SLA, for example, has
two parts:

- **Region-level:** for EC2 with instances running in **two or more** Availability Zones of a
  Region, a monthly uptime of at least 99.99 %.
- **Instance-level:** for each single instance, at least 99.5 %.

If AWS misses the promise, you get **service credits**: a percentage off that month's EC2 bill, on
a scale that rises with the downtime. They aren't paid automatically: you claim them by opening a
case in the AWS Support Center within the time the SLA sets.

Notice what the SLA rewards: the higher figure needs several zones. And notice what it doesn't do:
credits pay back part of the bill, not the café's lost orders. An SLA describes AWS's side of the
shared responsibility model (lesson 4.1); your app's availability depends on how you build it.

## Common mistakes

- **Redundancy in one zone.** Two instances in one zone share every zone-level failure.
- **Forgetting the quiet dependencies.** A single NAT gateway or one database can stop everything.
- **Treating the SLA as a design.** It's a refund policy for part of the bill.
- **Multi-AZ everywhere by default.** Development rarely needs it; spend where availability
  matters.

## Recap

- Availability is the share of time the app does its job; each extra nine allows a tenth of the
  downtime.
- High availability recovers quickly; fault tolerance keeps working without a pause.
- Redundancy only helps across failure boundaries, usually Availability Zones.
- The café's single points of failure were the database, the NAT gateway and the Region.
- An AWS SLA pays service credits when missed; you claim them, and they don't cover lost business.

**You now know how to keep the café up when parts fail.** Next, lesson 23.2 prepares for the
failures redundancy can't fix: backups and recovery objectives.
