---
slug: cost-optimization
title: "Cost optimization"
topic: governance-and-cost
kind: concept
summary: "Lower the café's bill in order: see where money goes, delete and resize, turn things off at night, then commit with Savings Plans or Spot."
goal: "Find costs with Cost Explorer and cost allocation tags, act on rightsizing advice, schedule idle time, and choose Savings Plans, Reserved Instances or Spot."
requires: [aws-pricing, budgets-and-billing-alerts, ec2-costs]
api: ["aws ce get-cost-and-usage"]
aliases: [cost-optimization-levers]
tags: [cost, cost-explorer, tags, savings-plans, spot, trusted-advisor]
related: [budgets-and-billing-alerts, ec2-costs, aws-organizations, auto-scaling-groups]
---
## Why you need it

> **Key idea:** you can't cut what you can't **see**; find the cost first, then pick the **lever**.

The café's ordering app runs, and the bill has grown: load balancers, a NAT gateway, two
instances, a Multi-AZ database. Lesson 5.2's budget says *that* it's more than planned; it doesn't
say *why*, or what to do. Cost optimization is a short loop: see where the money goes, remove what
isn't needed, size the rest right, and only then commit to discounts.

AWS's Well-Architected Framework defines the goal as the ability to run systems that deliver
business value at the lowest price point. Lowest price point, not lowest price: a cheaper
database that loses orders is no saving.

## See the costs

> **Key idea:** **Cost Explorer** shows costs by service, account and **tag**, once the tag is **activated**.

**AWS Cost Explorer** charts your costs and usage. You enable it by opening it once in the
console; AWS then prepares the current month and the previous 13 months, and a forecast. Viewing
it in the console costs nothing; each request to its API is charged.

Grouping by service shows *what* costs money. Grouping by **tag** shows *which project*. Every café
resource carries `Project=cafe`, but tags don't appear in billing until you **activate** them as
**cost allocation tags**. AWS notes it can take up to 24 hours for a new tag key to appear for
activation, and up to 24 more to activate it:

```bash
aws ce update-cost-allocation-tags-status \
  --cost-allocation-tags-status TagKey=Project,Status=Active
```

From then on, costs are reported per tag value. This asks for last month's costs of everything
tagged `Project=cafe`, split by service:

```bash
aws ce get-cost-and-usage \
  --time-period Start=2026-11-01,End=2026-12-01 \
  --granularity MONTHLY --metrics UnblendedCost \
  --filter '{"Tags":{"Key":"Project","Values":["cafe"]}}' \
  --group-by Type=DIMENSION,Key=SERVICE
```

Tags apply only from activation onwards; costs from before are reported without them.

`Project` is a **user-defined** tag. AWS also offers **AWS-generated** tags, such as
`aws:createdBy`, which records who created a resource; you activate those separately. Activated
tags also appear as columns in the **Cost and Usage Report** (CUR 2.0), the most detailed billing
data, which **Data Exports** delivers to an S3 bucket on a schedule.

## Remove and resize

> **Key idea:** the cheapest resource is one you **delete**; the next cheapest is one the **right size**.

Most savings start with leftovers: instances from a test, unattached EBS volumes, Elastic IP
addresses, an old NAT gateway, snapshots nobody needs. Lesson 6.4 showed that stopped instances
still pay for their volumes, and every lesson's clean-up exists for this reason.

Then size what remains. **AWS Compute Optimizer** analyzes the configuration and CloudWatch
metrics of resources such as EC2 instances, Auto Scaling groups, EBS volumes, Lambda functions and
RDS databases, and recommends a better size or flags them as idle. It does nothing until you
**opt in**, and then looks at the last 14 days of metrics.

**Cost Optimization Hub** collects recommendations across accounts and Regions in one place:
rightsizing, idle resources to delete, Savings Plans and Reserved Instances, each with its
estimated monthly saving.

## Turn it off

> **Key idea:** a development environment that runs **all night** pays for nobody.

On-Demand resources cost money for every hour they exist. The café's development copy is used
during working hours only, so it can sleep:

- Auto Scaling **scheduled actions** (lesson 7.3) can set the development group to zero in the
  evening and back to one in the morning.
- Instances outside a group can be stopped; RDS instances can be stopped too, for a limited time.
- Things charged by the hour whether used or not, such as NAT gateways, load balancers and public
  IPv4 addresses, are better deleted and rebuilt from a template (chapter 18).

Production stays on, and Auto Scaling (lesson 7.3) already shrinks it when lunch is over.

## Commit for a discount

> **Key idea:** for usage you're **sure** of, a **Savings Plan** trades a one- or three-year **commitment** for lower prices.

**Savings Plans** give lower prices in exchange for committing to a set amount of usage per hour
for **one or three years**, paid all upfront, partly upfront or not upfront. The types:

| Plan | Applies to |
|---|---|
| Compute | EC2 of any family, size or Region; also Fargate and Lambda |
| EC2 Instance | One instance family in one Region; any size |
| Database | Database services such as RDS, Aurora and DynamoDB |
| SageMaker AI | SageMaker AI instances |

The more flexible the plan, the smaller the discount. **Reserved Instances** are the older model:
a commitment to specific instances, still used for services such as RDS. A **regional** EC2
Reserved Instance applies in any zone of its Region and, for Linux/Unix with default tenancy, to
any size in its family. A **Standard** Reserved Instance gives the bigger discount; a
**Convertible** one can be exchanged for other instance types during its term. Neither Savings
Plans nor Reserved Instances can be bought on the free plan. Cost Explorer recommends a
commitment from your past usage. Commit only to the steady part: the café's two always-on
instances, not the lunch peak.

**Spot Instances** use spare EC2 capacity at a steep discount, but EC2 can interrupt them with a
two-minute warning (lesson 6.4). They suit work that can stop and start again, such as batch jobs
or data processing; not the café's only API instance.

## Ask for a review

> **Key idea:** **Trusted Advisor** checks the account; the **Support plan** decides how much of it you see.

**AWS Trusted Advisor** inspects an account and recommends changes in categories such as cost, security, fault
tolerance, performance and service limits. With **Basic Support**, the free plan every account has,
you get all service limit checks and selected security and fault tolerance checks, refreshed by
hand. All checks, including the cost checks, need Business Support+, Enterprise Support or
Unified Operations. (Developer and Business Support end on 1 January 2027.)

> **You might think:** "The cheapest Region and the smallest instances are always the best choice."
>
> **Actually:** a cost cut that breaks a requirement is a false saving. Data rules and latency
> decide the Region (lesson 3.1), and an undersized database slows every order. Optimize cost
> within what the café needs, not instead of it.

## Common mistakes

- **Committing before cleaning up.** A Savings Plan for instances you should have deleted locks in
  the waste.
- **Tags not activated.** Resources are tagged, but Cost Explorer can't group by the tag until it
  is activated.
- **Forgetting idle charges.** NAT gateways, load balancers and public IPv4 addresses cost money
  even with no traffic.
- **Spot for work that can't be interrupted.** Use it for jobs that can restart.

## Recap

- Cost Explorer shows costs by service, account and activated cost allocation tag.
- Delete leftovers first, then rightsize with Compute Optimizer; Cost Optimization Hub gathers the
  advice.
- Turn development off outside working hours; production scales with demand.
- Savings Plans and Reserved Instances discount steady usage for one or three years; Spot suits
  interruptible work.
- Trusted Advisor's full set of checks comes with the higher Support plans.

**You now know how to find and cut the café's costs.** Next, chapter 23 turns to reliability:
lesson 23.1 explains high availability.
