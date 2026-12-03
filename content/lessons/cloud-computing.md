---
slug: cloud-computing
title: "Cloud computing"
topic: cloud-computing
kind: concept
summary: "What the cloud is and why a small business would use it: renting IT over the internet, paying as you go, elasticity, CapEx vs. OpEx, and its limits."
goal: "Explain cloud computing in your own words, tell CapEx from OpEx and scalability from elasticity, and say when the cloud doesn't save money."
requires: []
api: []
aliases: [cloud-computing-essentials, capex-to-opex]
tags: [cloud, fundamentals, pay-as-you-go, elasticity, capex, opex]
related: [cloud-service-models, cloud-deployment-models, amazon-web-services, aws-pricing]
---
## Why you need it

> **Key idea:** the café's IT problems are **hardware** problems: it owns one server, and that server has limits.

Corner Café takes orders on a website. The ordering app runs on one small server in the back office.
Three things keep going wrong:

- **It dies at lunchtime.** When the server's disk fails during the busiest hour, nobody can order
  until someone buys a part and fixes it.
- **The holiday rush is too much.** A few days a year, orders arrive faster than the server can
  answer. The rest of the year, the same server sits mostly idle.
- **Growth costs money up front.** A second shop is opening. A bigger server, a spare one and a
  backup drive all have to be bought before the first customer walks in.

This course follows the café as it moves to the cloud. This lesson explains what that means, what
it fixes, and what it doesn't.

## Cloud computing

> **Key idea:** cloud computing is **renting** IT resources over the internet, **on demand**, and **paying for what you use**.

AWS defines **cloud computing** as "the on-demand delivery of IT resources over the Internet with
pay-as-you-go pricing". You don't buy, own or maintain data centers and servers. You use computing
power, storage and databases from a **cloud provider** such as Amazon Web Services (AWS) when you
need them.

Three words in that definition matter:

- **On demand:** you ask for a server or a database and get it in minutes, with no order form,
  no delivery and no installation.
- **Over the internet:** you reach it from anywhere, through a website, a command line or code.
- **Pay as you go:** you pay for the time and amount you use, and you stop paying when you stop
  using it.

The provider owns the buildings, the hardware and the network, and keeps them running. Running
your servers in your own building is called **on-premises** ("on-prem"): what the café does today.

## Fixed costs and variable costs

> **Key idea:** the cloud swaps **CapEx** (buying up front) for **OpEx** (paying as you use).

Money for IT can be spent in two ways:

- **Capital expenditure (CapEx)** is money spent up front on things you own: the café's server,
  its spare, the backup drive. You pay before you know how much you'll use them.
- **Operational expenditure (OpEx)** is money spent over time on services you use, like the
  electricity bill.

AWS's overview of its cloud puts this first among six advantages: "trade fixed expense for variable
expense". The café no longer buys servers for the second shop months ahead; it pays for what the
second shop actually uses, starting the day it opens.

The other five advantages AWS lists:

| Advantage | What it means for the café |
|---|---|
| Economies of scale | Many customers' usage adds up, so prices can be lower |
| Stop guessing capacity | No server sized for the holiday rush all year |
| Speed and agility | A test server in minutes, not weeks |
| No data centers to run | No back-office server to fix at lunchtime |
| Go global in minutes | Run near customers in other countries |

## Scalability and elasticity

> **Key idea:** **scalability** is being able to grow; **elasticity** is growing *and shrinking* as you need.

AWS's Well-Architected Framework defines the two words this way:

- **Scalability** is a system's ability to grow to handle more demand. You can scale **vertically**
  (a bigger computer) or **horizontally** (more computers sharing the work).
- **Elasticity** is acquiring resources when you need them and releasing them when you don't. In the
  cloud, this can happen automatically.

The café's holiday rush is the classic case. On-premises, the café would buy enough server for its
busiest day and leave most of it idle the rest of the year, or buy less and turn customers away.
In the cloud, it can add servers for the rush and remove them afterwards, paying only for those
days. Lesson 7.3 sets that up.

## When the cloud isn't cheaper

> **Key idea:** you pay for what **runs**, not what's **busy**: savings come from turning things off and sizing them right.

The cloud can save money, but it doesn't happen by itself. Pay-as-you-go means you pay for every
hour a server runs, even if nobody uses it. AWS's own cost guidance gives the example of
development and test environments that are only needed during working hours. Stopping them when
they aren't in use, 40 hours a week instead of 168, cuts their running time by about 75%.

> **You might think:** "Moving to the cloud always makes IT cheaper."
>
> **Actually:** a server copied to the cloud and left running all the time, sized for the busiest
> day, can cost as much as before, or more. AWS's cost advice is to "adopt a consumption model":
> pay for what you consume and increase or decrease usage as the business needs.

There are also costs that don't show up on a hardware invoice: the time to learn new tools, and
the work of moving the app. Lesson 5.1 explains what decides the bill, and lesson 5.2 sets up a
budget that warns you before it grows.

## Common mistakes

- **Thinking "the cloud" is one place.** It's the provider's data centers, in many locations;
  chapter 3 shows where.
- **Expecting savings without changes.** Turn off what isn't needed and size servers to the real
  load.
- **Confusing scalability with elasticity.** A system that can grow but never shrinks keeps the
  bill at its peak.
- **Treating OpEx as free.** No upfront cost doesn't mean no cost; watch the monthly bill.

## Recap

- Cloud computing is the on-demand delivery of IT resources over the internet with pay-as-you-go
  pricing.
- On-premises means running your own servers in your own building.
- The cloud trades CapEx (buying up front) for OpEx (paying for what you use).
- Scalability is the ability to grow; elasticity is growing and shrinking with demand.
- The cloud only saves money if you turn off and resize what you don't need.

**You now know what cloud computing is and what it can fix for the café.** Next, lesson 1.2
explains the three main ways to use the cloud, and how much each leaves to you.
