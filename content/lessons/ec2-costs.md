---
slug: ec2-costs
title: "EC2 costs"
topic: amazon-ec2
kind: concept
summary: "What an instance costs and when: per-second On-Demand, what a stopped instance still charges, public IPv4 addresses, Spot Instances and commitment discounts."
goal: "Explain On-Demand billing, what stops and what keeps charging when an instance stops, when Spot fits, and what Savings Plans and Reserved Instances trade."
requires: [ec2-instances, instance-types-and-ebs-volumes, aws-pricing]
api: ["aws ec2 describe-volumes", "aws ec2 describe-addresses", "aws ec2 stop-instances"]
aliases: [ec2-pricing-models]
tags: [ec2, pricing, on-demand, spot, savings-plans, elastic-ip]
related: [aws-pricing, budgets-and-billing-alerts, instance-types-and-ebs-volumes, cost-optimization]
---
## Why you need it

> **Key idea:** an instance's bill has **several parts**, and stopping it ends **only one** of them.

The café's owner asks a fair question: "If I stop the server at night, does it cost nothing?" The
answer is "less, not nothing". Lesson 5.1 showed that AWS charges for what runs, what's stored and
what's kept. An EC2 instance touches all three. This lesson takes the bill apart, then looks at
the ways AWS offers to pay less.

## On-Demand

> **Key idea:** **On-Demand** instances are billed **by the second** while **running**, with a **60-second minimum**.

Every instance you've launched so far is an **On-Demand Instance**: no commitment, a fixed price
per second for its type and Region, and you can stop or terminate it at any time. You pay only for
the seconds it's in the `running` state, with a minimum of 60 seconds each time it starts. AWS
recommends On-Demand for short-term or irregular workloads that can't be interrupted, which is
where every new app starts.

The instance's **state** decides whether its compute is billed. A stopped instance can be started
again, which takes it back through `pending`; a terminated one is gone for good:

```flow
pending: pending | starting @neutral
running: running | billed @primary
stopped: stopped | compute not billed @blue
terminated: terminated | gone @neutral
pending -> running
running -> stopped: stop
running -> terminated: terminate
stopped -> terminated: terminate
```

## What a stopped instance still costs

> **Key idea:** **storage** and **addresses** keep charging whatever the instance's state.

When an instance stops, compute charges stop, but some resources around it keep costing money:

- **EBS volumes.** The root volume and any data volumes stay, and their storage keeps being charged.
- **Elastic IP addresses.** An **Elastic IP address** is a public IPv4 address you keep until you
  release it, so it survives stops. AWS charges for every Elastic IP address in your account,
  whether it's attached to an instance or not.
- **Snapshots and AMIs** you created (lesson 6.3) are charged for the data they store.

A plain public IPv4 address, the kind lesson 6.2's instance got, behaves differently: it's
released when the instance stops and a new one is assigned when it starts. While the instance runs,
AWS charges for that address by the hour, like every public IPv4 address. Lesson 11.5 shows how
private instances reach AWS services without one.

To find what still costs money after a test, list volumes that aren't attached to anything and the
Elastic IP addresses you hold:

```bash
aws ec2 describe-volumes \
  --filters Name=status,Values=available \
  --query 'Volumes[].[VolumeId,Size,CreateTime]' --output table
aws ec2 describe-addresses \
  --query 'Addresses[].[PublicIp,AllocationId,InstanceId]' --output table
```

> **You might think:** "Stopping the instance is enough to stop paying."
>
> **Actually:** it stops the compute charge. Volumes, Elastic IP addresses and snapshots keep
> charging until you delete or release them. For a server you no longer need, terminate it.

Stopping still makes sense for a test server you'll start again: `aws ec2 stop-instances
--instance-ids "$ID"` keeps its disk for next time. On a stop, EC2 shuts the operating system down,
so anything only held in memory is lost.

## Spot Instances

> **Key idea:** **Spot** is spare capacity at a **discount** that AWS can **take back** with **two minutes'** notice.

A **Spot Instance** runs on EC2 capacity that's unused at the moment, for less than the On-Demand
price. The catch: when EC2 needs the capacity back, it **interrupts** the instance. It sends an
interruption notice two minutes before, which your code can see through Amazon EventBridge
(lesson 16.4) or the instance's metadata.

Spot suits work that can stop and pick up again: batch jobs, data analysis, background processing.
For the café, re-rendering every menu photo overnight could run on Spot. The only copy of the
ordering API should not. Auto Scaling groups (lesson 7.3) can mix On-Demand and Spot Instances, so
a lost Spot Instance is replaced automatically.

## Paying less for steady use

> **Key idea:** **commit** to one or three years of use, and the hourly price drops.

Once the café knows it runs at least two instances all year, it can commit and save:

| Option | You commit to | Flexibility |
|---|---|---|
| **Compute Savings Plans** | An amount per hour, in USD, for 1 or 3 years | Any instance family, size, OS or Region; also Fargate and Lambda |
| **EC2 Instance Savings Plans** | An amount per hour for one instance family in one Region | Size and OS can change |
| **Reserved Instances** | A specific instance configuration, such as type and Region, for 1 or 3 years | Least |

You pay the commitment whether you use it or not, with all, part or nothing paid upfront. AWS
suggests Savings Plans when you can commit to an amount but not to a configuration. The free plan
leaves these purchases out (lesson 2.2); lesson 22.2 helps the café choose when the time comes.

Three more options, in one line each: **Dedicated Hosts** give you a whole physical server, mainly so
you can bring software licenses that count sockets or cores; **Dedicated Instances** run on
hardware used by your account alone, without choosing the server; **Capacity Reservations** reserve
capacity in one Availability Zone, billed whether you use it or not.

## Common mistakes

- **Stopping instead of terminating** a server you'll never use again; its volumes keep charging.
- **Holding Elastic IP addresses "just in case".** Each one is charged, attached or not.
- **Running the only copy of a service on Spot.** An interruption takes it down.
- **Committing too early.** Buy Savings Plans after months of steady usage, not in week one.
- **Forgetting the 60-second minimum** in scripts that start and stop instances every few seconds.

## Recap

- On-Demand instances are billed per second while running, with a 60-second minimum per start.
- A stopped instance has no compute charge, but its volumes, Elastic IP addresses and snapshots
  still cost money.
- Every public IPv4 address is charged by the hour; Elastic IP addresses even when unattached.
- Spot Instances are discounted spare capacity, interrupted with a two-minute notice.
- Savings Plans and Reserved Instances trade a 1- or 3-year commitment for lower prices.

**You now know what the café's servers cost and when.** Next, chapter 7 adds a second server and a
load balancer in front: lesson 7.1 explains Elastic Load Balancing.
