---
slug: regions
title: "Regions"
topic: global-infrastructure
kind: concept
summary: "Where your resources live: what a Region is, how to choose one for the café, global vs. regional services, opt-in Regions, and the separate clouds."
goal: "Explain what an AWS Region is, choose one by data rules, distance, services and price, tell global from regional services, and enable an opt-in Region."
requires: [amazon-web-services, aws-cli]
api: ["aws account list-regions", "aws account get-region-opt-status"]
aliases: [choosing-an-aws-region, global-vs-regional-services]
tags: [regions, global-infrastructure, opt-in-regions, partitions, data-residency]
related: [availability-zones, edge-locations, aws-cli, aws-pricing]
---
## Why you need it

> **Key idea:** almost everything you create in AWS lives in **one Region** that you choose.

On AWS, the café's server will still sit somewhere real: in data centers in one part of the world.
Before creating anything, the café has to decide **where**. That choice affects how fast the app
feels, which laws apply to its data, which services it can use, and what it pays.

This lesson explains what a Region is, how to choose one, and which services don't belong to any
single Region.

## What a Region is

> **Key idea:** a **Region** is a physical location with several **Availability Zones**, isolated from every other Region.

AWS describes a **Region** as a physical location in the world where it has multiple
**Availability Zones**: groups of data centers that lesson 3.2 explains. Each Region is designed to
be isolated from the others, so a problem in one Region doesn't spread to the next.

Every Region has a **code** and a **name**:

| Code | Name |
|---|---|
| `eu-west-1` | Europe (Ireland) |
| `eu-central-1` | Europe (Frankfurt) |
| `us-east-1` | US East (N. Virginia) |

You use the code in commands (`--region eu-west-1`, or `AWS_REGION` from lesson 2.5) and see the
name in the console's Region selector.

Regions are isolated in a way you'll notice on day one. The EC2 docs put it plainly: when you
view your resources, you see only the ones in the Region you selected, because AWS doesn't
automatically copy resources between Regions.

> **You might think:** "My server has disappeared from the console. Someone deleted it."
>
> **Actually:** check the Region selector first. A server created in `eu-west-1` isn't listed while
> the console shows `us-east-1`. It's still running, and still costing money, in its own Region.

## Choosing a Region

> **Key idea:** choose by **data rules**, **distance** to users, **services** offered and **price**.

AWS's own guidance names four things to weigh:

| Question | Why it matters |
|---|---|
| Where may the data live? | Laws and contracts can require a country or area |
| Where are the users? | A Region close to most users lowers latency |
| Are the services there? | Not every service and feature is in every Region |
| What does it cost? | Prices differ between Regions |

The AWS Well-Architected Framework explains the last point: each Region runs within local market
conditions, so prices differ because of the cost of land, fiber, electricity and taxes. Its advice
is to pay for a more expensive Region only when latency or data rules require it. **Latency** is
the time a request takes to travel to the server and back; distance adds to it.

The café is in Europe, its customers are local, and its data should stay in the EU. `eu-west-1`
(Ireland) is enabled by default and close to the café, so it's the course Region; each lesson
checks that the service it introduces is offered there. If you live elsewhere,
pick a Region near you and set `AWS_REGION` to it; the commands work the same.

## Global and regional services

> **Key idea:** most services are **regional**; a few, such as **IAM**, are **global**.

Most services are **regional**: what you create belongs to one Region.

- An **EC2 instance** and the network it sits in exist in one Region.
- An **S3 bucket** is created in one Region and keeps its data there, though its *name* must be
  unique across all accounts in the partition (see below).
- An **RDS database** runs in one Region.

A few services are **global**: their resources don't belong to a Region.

- **IAM**: the users, groups, roles and policies from chapter 4 work in every Region.
- **Amazon CloudFront** (lesson 20.2) and **Amazon Route 53** (lesson 20.1) answer users from
  locations all over the world (lesson 3.3).

AWS's fault isolation guide adds a detail: these global services are managed from a single Region
(for IAM, CloudFront and Route 53, `us-east-1`), while the part that serves requests runs much more
widely. It's also why CloudFront's docs ask you to request the certificate for an HTTPS site in
`us-east-1` (lesson 20.2), whatever Region the rest of the site runs in.

## Opt-in Regions

> **Key idea:** Regions launched after **20 March 2019** are **off** until you enable them.

The Regions that existed before 20 March 2019 are **enabled by default**: you can use them as soon
as the account is ready. `eu-west-1` is one of them. Newer Regions, such as Europe (Spain) and
Europe (Zurich), are **opt-in Regions**: they don't appear in the console's Region selector, and
you can't create anything in them, until you enable them. You do that in the console (AWS Global
View, **Regions and Zones**) or with the `account` commands of the CLI. To list the Regions you can
use:

```bash
aws account list-regions \
  --region-opt-status-contains ENABLED_BY_DEFAULT ENABLED \
  --query 'Regions[*].RegionName'
```

It prints a JSON list of Region codes. To check one opt-in Region:

```bash
aws account get-region-opt-status --region-name eu-south-2
```

Disabling an opt-in Region later is not a clean-up: AWS's docs warn that it removes your access to
the resources there but doesn't delete them, and they keep costing money. Delete resources first.

This applies to accounts created with **Sign up for AWS (advanced)**, the path lesson 2.2 uses. An
account created with the newer **Sign up for AWS (new)** gets one Region assigned from the
country in its contact address (`us-east-2`, `eu-north-1` or `ap-southeast-2`) and can't choose
Regions or use opt-in Regions unless it activates advanced features.

## Separate clouds

> **Key idea:** a **partition** is a group of Regions with its own IAM; an account belongs to **one**.

AWS groups Regions into **partitions**. Your account lives in the standard `aws` partition.
Others are separate clouds with their own accounts, and you can't reach them from yours:

- **AWS GovCloud (US)**: isolated Regions for U.S. government agencies and customers with strict
  regulatory requirements; only AWS staff who are U.S. citizens may administer them.
- **AWS in China**: the Beijing and Ningxia Regions, with their own accounts.
- **AWS European Sovereign Cloud**: generally available since January 2026, with its first Region
  (`eusc-de-east-1`) in Germany, built for organizations whose rules require an EU-only cloud.

The café needs none of them.

## Common mistakes

- **Looking in the wrong Region.** Check the Region selector and `AWS_REGION` before deciding
  something is missing.
- **Spreading resources over many Regions by accident.** It complicates clean-up and the bill.
  Pick one Region and stay there.
- **Choosing by price alone.** Data rules and distance to customers come first.
- **Disabling a Region to "clean up".** Its resources keep running and keep costing money.
- **Creating IAM users "per Region".** IAM is global; one set works everywhere.

## Recap

- A Region is a physical location with several Availability Zones, isolated from other Regions;
  you see a Region's resources only while it's selected.
- Choose by data rules, distance to users, services offered and price; the course uses `eu-west-1`.
- Most services are regional; IAM, CloudFront and Route 53 are global.
- Regions launched after 20 March 2019 must be enabled before use; disabling one doesn't delete its
  resources.
- GovCloud (US), China and the European Sovereign Cloud are separate partitions with their own
  accounts.

**You now know where your AWS resources live and how to choose that place.** Next, lesson 3.2 looks
inside a Region: its Availability Zones.
