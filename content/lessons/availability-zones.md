---
slug: availability-zones
title: "Availability Zones"
topic: global-infrastructure
kind: concept
summary: "Separate data centers inside a Region: what an Availability Zone is, zone names vs. AZ IDs, why the café runs in two zones, and what crossing zones costs."
goal: "Explain what an Availability Zone is, read zone names and AZ IDs, describe what happens when a zone fails, and say why traffic between zones has a cost."
requires: [regions]
api: ["aws ec2 describe-availability-zones"]
aliases: [regions-and-availability-zones]
tags: [availability-zones, az-ids, high-availability, global-infrastructure, data-transfer]
related: [regions, edge-locations, elastic-load-balancing, high-availability]
---
## Why you need it

> **Key idea:** one building is a **single point of failure**; an Availability Zone lets you avoid it.

The café's back-office server lives in one room of one building. A power cut, a burst pipe or a
broken network cable there, and nobody can order lunch. Moving that server into one AWS data center
would only move the risk: AWS's EC2 docs say plainly that failures, although rare, can affect every
instance in the same location.

AWS's answer is to give each Region several **Availability Zones**, so the café can run copies of
its app in places that don't fail together. This lesson explains what a zone is, how to name one,
and what happens to the café when one goes dark.

## What an Availability Zone is

> **Key idea:** an **Availability Zone** is one or more **data centers** with their own power, cooling and network, far enough from the others not to fail with them.

A **data center** is a building full of servers, with its own power, cooling and network. An
**Availability Zone (AZ)** is one or more discrete data centers with redundant power, networking and
connectivity, housed in separate facilities. AWS's fault isolation whitepaper adds what makes zones
independent:

- Zones in a Region are **meaningfully distant**, up to 60 miles (about 100 km) apart, so that
  floods, fires or power cuts don't hit two at once.
- They're **close enough** to be linked by redundant, dedicated fiber with single-digit millisecond
  latency, fast enough to copy data between them as it's written.
- They don't share generators or cooling, and AWS rolls out its own updates to one zone at a time.

Every public Region has **at least three** Availability Zones. `eu-west-1` (Ireland) has three.

## Zone names and AZ IDs

> **Key idea:** a zone **name** (`eu-west-1a`) can differ between accounts; an **AZ ID** (`euw1-az1`) is the same place for everyone.

A zone's **name** is its Region code plus a letter: `eu-west-1a`, `eu-west-1b`, `eu-west-1c`. Its
**AZ ID** is a short Region prefix, `-az` and a number: `euw1-az1`, `euw1-az2`, `euw1-az3`.

Why two labels? In AWS's oldest Regions, Europe (Ireland) among them, accounts created **before
November 2025** have their names mapped to physical zones independently. Your `eu-west-1a` may be
another account's `eu-west-1b`. AWS did this to spread customers across zones, instead of everyone
crowding into zone "a". Accounts created from November 2025 get the same mapping. Inside your own
account it doesn't matter; it matters when two accounts must agree on a place, for example when one
shares a subnet with another. Then compare AZ IDs.

To see both for your Region:

```bash
aws ec2 describe-availability-zones \
  --filters Name=zone-type,Values=availability-zone \
  --query "AvailabilityZones[].{ZoneName:ZoneName,ZoneId:ZoneId}"
```

AWS's docs show the output for US East (Ohio); yours lists your Region's zones the same way:

```text
[
    {
        "ZoneName": "us-east-2a",
        "ZoneId": "use2-az1"
    },
    {
        "ZoneName": "us-east-2b",
        "ZoneId": "use2-az2"
    },
    ...
]
```

Without the filter, the list also includes any Local Zones and Wavelength Zones you've enabled
(lesson 3.3).

## Zonal and regional resources

> **Key idea:** some resources live in **one zone**; regional services spread themselves over **several**.

When you launch an EC2 instance, it runs in **one** zone, chosen by the subnet it's in; its disk
(an EBS volume) is in that zone too. AWS calls services like these **zonal**. Lesson 6.2 let AWS
pick the zone. AWS recommends exactly that for your first instances, and choosing a zone yourself
only when new instances must be close to, or apart from, existing ones.

**Regional** services are built on several zones for you. Amazon S3, for example, spreads requests
and data across multiple zones by default and is designed to recover from the loss of one.

> **You might think:** "AWS runs my instance in a Region, so if one data center fails, AWS moves it."
>
> **Actually:** an instance lives in one zone. The EC2 docs say that if all your instances are in a
> single location that fails, none of them is available. Running in two zones is your job.

## The café in two zones

> **Key idea:** run the app in **two zones** behind one front door, and a zone failure becomes a **non-event** for customers.

From chapter 7 on, the café runs two copies of its API, each in a different zone, behind a **load
balancer**: a front door that sends each request to a healthy copy. Here's what happens when one
zone loses power:

```sequence
@steps
actor c: Customer @neutral
actor l: Load balancer | lesson 7.1 @primary
actor a: Café API | zones a and b @blue
c -> l: GET /menu
l -> a: to the copy in zone a
a -> l: the menu
l -> c: 200, the menu
note a: zone a loses power
l -> a: health check: zone a fails
note l: stop sending to zone a
c -> l: GET /menu
l -> a: to the copy in zone b
a -> l: the menu
l -> c: 200, the menu
```

The customer never sees the outage. Two copies cost more than one, so this is a choice: the price of
staying open. Lesson 23.1 looks at it again for the whole app.

## Traffic between zones

> **Key idea:** data that crosses **zones** inside a Region usually has a **charge**.

Copies in two zones talk to each other: the API reads the database, the database copies its data.
AWS's cost reports list data transfer between Availability Zones as its own usage type
(the docs' example is `USE2-DataTransfer-Regional-Bytes` for US East (Ohio)), metered on
**both** sides, out of one resource and
into the other. The docs add that some services don't charge for traffic inside a Region; each
service's pricing page says which. It's one more line on the bill that the budget from lesson 5.2
watches.

## Common mistakes

- **Everything in one zone.** One zone failure then takes the whole app down.
- **Comparing zone names across accounts.** Use AZ IDs; names may map differently.
- **Assuming a Region failure is the same as a zone failure.** Two zones protect against one zone;
  a whole Region going down is lesson 23.3.
- **Ignoring traffic between zones.** It's metered both ways.

## Recap

- An Availability Zone is one or more data centers with independent power, cooling and network,
  up to about 100 km from the other zones in its Region.
- Every public Region has at least three zones; `eu-west-1` has three.
- Zone names (`eu-west-1a`) can map differently per account; AZ IDs (`euw1-az1`) don't.
- EC2 instances and EBS volumes are zonal; S3 spreads itself over zones.
- Two copies in two zones behind a load balancer keep the café open when a zone fails.
- Data transfer between zones is usually charged, in both directions.

**You now know how a Region is built and why the café will run in two zones.** Next, lesson 3.3
looks at the places AWS reaches beyond its Regions: edge locations.
