---
slug: disaster-recovery-strategies
title: "Disaster recovery strategies"
topic: reliability
kind: concept
summary: "When a whole Region fails: backup and restore, pilot light, warm standby and multi-site active/active, each trading cost against recovery time."
goal: "Describe AWS's four disaster recovery strategies, match each to an RTO and RPO and its cost, and choose one for the café."
requires: [backups-and-recovery-objectives, high-availability, regions]
aliases: []
tags: [reliability, disaster-recovery, pilot-light, warm-standby, multi-region]
related: [backups-and-recovery-objectives, high-availability, regions, amazon-route-53]
---
## Why you need it

> **Key idea:** Multi-AZ survives a **zone**; surviving a **Region** needs a plan made **in advance**.

Lesson 23.1 spread the café over two Availability Zones. That covers the common failures: an
instance, a data center, a zone. A problem that affects a whole Region is much rarer, but it does
happen. AWS publishes **post-event summaries** of major service events; one of them describes an
Amazon DynamoDB service disruption in us-east-1 in October 2025.

AWS's disaster recovery whitepaper puts it this way: for the loss of one data center, a
well-architected, highly available workload may only need backup and restore. If your idea of a
disaster includes losing a **Region**, or rules require it, you need one of the strategies below,
and you need it before the day you use it.

## Four strategies

> **Key idea:** the **more** you run in the second Region **before** the disaster, the **faster** and **costlier** recovery is.

The whitepaper sorts disaster recovery into four strategies, from cheap and slow to expensive and
fast. The second Region for the café would be Frankfurt (`eu-central-1`).

| Strategy | RPO | RTO |
|---|---|---|
| Backup and restore | Hours | 24 hours or less |
| Pilot light | Minutes | Tens of minutes |
| Warm standby | Seconds | Minutes |
| Multi-site active/active | Near zero | Potentially zero |

The figures come from the Well-Architected reliability pillar; your own depend on how you build
and how often you practise.

## Backup and restore

> **Key idea:** **backup and restore** keeps only **copies**; everything else is rebuilt from **code**.

The data is copied to the other Region: the cross-Region copies from AWS Backup (lesson 23.2), S3
replication for the photos. On the day, you deploy the whole infrastructure from templates
(chapter 18) and restore the data. The whitepaper is clear that you must redeploy the
infrastructure, configuration and application code as well as the data, so all of it must be
code. It's the cheapest strategy and the slowest: the RPO is the time since the last copy, and the
RTO is however long the rebuild takes. Practice it to find out.

## Pilot light

> **Key idea:** a **pilot light** keeps the **data** live in the second Region; the servers are **off**.

The database is replicated continuously to the second Region and is always on. The rest of the
core infrastructure is set up too, but servers such as the API's are "switched off": an Auto
Scaling group with zero instances, for example. Recovery means turning them on and scaling up.
The RPO drops to the replication lag; the RTO to the time it takes to start servers.

## Warm standby

> **Key idea:** a **warm standby** is a **small** but **working** copy that can take traffic at once.

The second Region runs a scaled-down but fully functional copy of production: one API instance, a
small database replica. AWS's note on the difference: a pilot light can't process requests
without some action first; a warm standby can handle traffic at reduced capacity immediately,
and only needs scaling up. Because it's always running, it can also be tested continuously.

## Multi-site active/active

> **Key idea:** **active/active** serves users from **both** Regions all the time, so there is no failover.

Both Regions serve traffic all the time, and DNS (lesson 20.1) sends each customer to one of them.
If a Region fails, its traffic goes to the other. It's the most complex and costly strategy, and
can bring the recovery time close to zero. The hard part is the data: writes in two places must
not conflict. A variant, **hot standby**, runs the full copy in the second Region but sends it no
traffic until needed.

> **You might think:** "Active/active means we never need backups."
>
> **Actually:** replication copies a bad `DELETE` to every Region within moments. AWS's
> whitepaper notes that recovery from data corruption or deletion always takes longer than zero;
> backups are still required, and should be tested.

## Recovering well

> **Key idea:** fail over with **data plane** actions only, and **practice** until it's boring.

Three pieces of advice from the whitepaper apply to every strategy:

- **Use the data plane.** AWS divides services into a **data plane**, which delivers the service
  (answering DNS queries, serving requests), and a **control plane**, which configures it (creating
  resources, changing settings). Data planes typically have higher availability design goals
  than control planes, so failover should rely on data plane operations only, prepared in advance.
- **Protect against data disasters too.** Replication protects against losing a Region, not
  against a corrupted table: keep point-in-time backups in the recovery Region.
- **Test regularly.** A plan you haven't practised is a guess. **AWS Resilience Hub** tracks
  whether a workload is likely to meet its RTO and RPO.

For servers outside AWS, or EC2 workloads without RDS, **AWS Elastic Disaster Recovery** replicates
whole servers into an AWS Region at block level, ready to launch on the day.

## The café's choice

> **Key idea:** choose the **cheapest** strategy that meets the **RTO and RPO**.

Lesson 23.2 set the café's targets: an RPO of minutes for orders and an RTO of an hour. Backup and
restore with daily copies can't meet the RPO; a full active/active setup costs more than the café
earns from online orders in a bad hour. A **pilot light** fits: the database replicated to
Frankfurt, the infrastructure ready as a template, the API's Auto Scaling group at zero until
needed. Note one catch from lesson 10.3: RDS can't create a read replica of an instance whose
password it manages in Secrets Manager, so the cross-Region copy needs another route, such as
AWS Backup's cross-Region copies with a shorter schedule, or Aurora Global Database (lesson 10.4).

## Common mistakes

- **No plan until the disaster.** Every strategy needs preparation in the second Region.
- **Infrastructure built by hand.** Backup and restore only works if the rest can be rebuilt from
  code.
- **Failover that depends on the control plane.** Prepare resources in advance; flip with data
  plane actions.
- **Never rehearsing.** Measure the real recovery time against the RTO.

## Recap

- A Region-wide event is rare but real; Multi-AZ alone doesn't cover it.
- Backup and restore, pilot light, warm standby and active/active trade cost against recovery time.
- A pilot light keeps data live and servers off; a warm standby can serve traffic at once.
- Replication copies mistakes too: keep backups, and test recovery regularly.
- The café's RTO and RPO point to a pilot light in `eu-central-1`.

**You now know how to plan for losing a whole Region.** Next, chapter 24 looks at the café's
architecture as a whole, starting with lesson 24.1: the AWS Well-Architected Framework.
