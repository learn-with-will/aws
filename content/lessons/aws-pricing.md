---
slug: aws-pricing
title: "AWS pricing"
topic: costs
kind: concept
summary: "What decides an AWS bill: time running, size, storage, requests and data going out; free plan credits; estimates with the Pricing Calculator; Support plans."
goal: "Name what drives an AWS bill, explain how credits and always-free offers apply, estimate costs with the Pricing Calculator, and compare Support plans."
requires: [aws-accounts, regions]
aliases: [aws-pricing-fundamentals]
tags: [pricing, costs, free-tier, pricing-calculator, support]
related: [budgets-and-billing-alerts, aws-accounts, ec2-costs, cost-optimization]
---
## Why you need it

> **Key idea:** in AWS you **pay for what you use**, so every choice you make shows up on the bill.

The café's owner asked one question before agreeing to the move: "What will IT cost each month?"
With the back-office server, the answer was easy, because the money was spent up front. In AWS
there is no up-front price list for "the café". There are prices for running a server for an
hour, storing a gigabyte for a month, or sending data to a customer's phone, and the bill adds
them up.

This lesson explains what you pay for, what the free plan's credits cover, how to estimate a bill
before you build anything, and what AWS Support costs. It has no prices: they differ by Region
and change often. The **AWS Pricing Calculator** always has the current ones.

## What you pay for

> **Key idea:** most of a bill comes from **compute**, **storage** and **data going out**.

AWS's guide to how its pricing works names three basics:

- **Compute**: a server or a function, paid for by the time it runs. An EC2 instance is charged by
  the hour or by the second from launch until you stop or terminate it.
- **Storage**: data kept in S3, on disks or in databases, paid for by the amount and how long you
  keep it.
- **Outbound data transfer**: data that leaves AWS, for example a menu page sent to a customer's
  phone. AWS's guide says that, in most cases, data coming in from the internet isn't charged.

Many services add their own items on top, such as the number of **requests** (each file read
from S3 is one) or a public IPv4 address charged by the hour (lesson 6.2). Data moving between
Availability Zones inside a Region can be charged too; lesson 3.2 shows why the café still uses
two zones.

**The Region changes the price.** The same instance type can cost a different amount in
`eu-west-1` than in `us-east-1`. Lesson 3.1 listed price as one reason to pick a Region.

**Pay-as-you-go** is the default: no contract, no minimum, and you can stop at any time. For
steady, predictable use, AWS also offers discounts for a commitment of one or three years
(Savings Plans and Reserved Instances) and spare capacity at a discount (Spot Instances). Lessons
6.4 and 22.2 cover them; until then, the café pays as it goes.

> **You might think:** "If nothing is running, nothing is costing me."
>
> **Actually:** storage, kept IP addresses and many other resources cost money while they simply
> exist. A stopped server still has its disk (lesson 6.4). Deleting what you no longer need is
> the only way to stop paying for it.

## Free plan credits and always-free offers

> **Key idea:** **credits** pay for usage first; **always-free** offers don't use credits at all.

Lesson 2.2 chose a plan for your account. Here's how the bill works on each:

- **Credits.** New accounts get USD 100 in credits at sign-up and can earn up to USD 100 more by
  completing activities. Usage that isn't free is paid from the credits first.
- **Free plan.** Nothing is charged. The plan ends after six months or when the credits are used
  up, whichever comes first. It doesn't include services and purchases that could use up your
  credits, such as Savings Plans and Reserved Instances. After that, the account closes unless you upgrade to the paid plan.
- **Paid plan.** All services are available. Credits still pay first; usage beyond them is charged.
- **Always free.** Some services have a monthly amount that is free on both plans; AWS's docs give
  the first 25 GB of DynamoDB storage as an example. AWS's free tier page lists them.

So even on the free plan, it's worth knowing what each lesson costs: every hour a server runs
uses up credits, and credits that run out end the plan early.

## Estimating with the Pricing Calculator

> **Key idea:** the **AWS Pricing Calculator** estimates a bill **before** you build anything.

The **AWS Pricing Calculator** at `calculator.aws` is a free website. You add the services you plan
to use, describe how much you'll use them, and it shows a monthly estimate and the calculation
behind it. You don't need any experience with AWS to use it.

For the café, an estimate for Track 2 would list:

| Service | What you enter |
|---|---|
| Amazon EC2 | Two instances, hours a month |
| Elastic Load Balancing | One load balancer |
| Amazon RDS | One small database, storage |
| Amazon S3 | Gigabytes of photos, requests |
| Data transfer | Gigabytes sent to customers |

Groups keep the estimate tidy (one group per environment, for example). You can save an estimate
as a link, or export it as CSV or PDF to show the owner.

> **You might think:** "The calculator's total is what I'll pay."
>
> **Actually:** it's an estimate of what you entered, and AWS's docs note it doesn't include taxes.
> Anything you forgot, such as data transfer or a second environment, isn't in it. Compare it with
> the real bill in Cost Explorer (lesson 5.2) after the first month.

## AWS Support plans

> **Key idea:** **Basic** support is free for everyone; paid plans add access to AWS engineers.

Every account has **Basic** support: answers to account and billing questions, the forums, service
health checks and the documentation. For technical help with your own systems, AWS sells
monthly plans:

| Plan | Adds |
|---|---|
| Business Support+ | 24/7 engineers, AI-assisted answers |
| Enterprise Support | A Technical Account Manager |
| Unified Operations | Experts for critical workloads |

The plans changed recently. **Developer** and **Business** Support end on **1 January 2027**
(except in AWS GovCloud), and so does Enterprise On-Ramp; their customers can move to Business
Support+ or Enterprise Support before then. Older guides and exam material still mention them. The café stays on Basic, which costs nothing.

Much of the help is free, whatever the plan:

- **Documentation, whitepapers and blogs** on AWS's websites, and **AWS Prescriptive Guidance**
  for tested patterns and migration advice.
- **AWS re:Post**, AWS's question-and-answer community, and its **Knowledge Center** of answers to
  common questions.
- The **AWS Health Dashboard** and the **AWS Health API**, which report events that affect your
  account, such as planned maintenance or, in lesson 13.2, a leaked access key.
- **AWS Trust and Safety**, to report abuse coming from AWS resources, such as spam.

For more, there are people: **AWS Partners**, which are independent software vendors (ISVs) and
system integrators, many selling through **AWS Marketplace**, a catalog of third-party software you
buy and are billed for through AWS; **AWS Professional Services**; and AWS **solutions
architects**.

## Common mistakes

- **Forgetting data transfer.** Data going out to customers is charged; put it in the estimate.
- **Assuming the free plan means "no limits".** Credits run out, and the plan ends after six
  months.
- **Comparing prices across Regions by memory.** Use the calculator for each Region you consider.
- **Paying for a Support plan you don't need.** Basic covers billing and account questions.

## Recap

- Compute, storage and outbound data transfer drive most bills; requests, IP addresses and
  data between zones add to them.
- Prices differ by Region; pay-as-you-go is the default, commitments and Spot give discounts.
- Credits pay first; always-free offers cost nothing on either plan.
- The AWS Pricing Calculator estimates a bill before you build; it excludes taxes and anything you
  leave out.
- Basic support is free; Developer and Business Support end on 1 January 2027.

**You now know what makes an AWS bill.** Next, lesson 5.2 sets up a budget that warns you before
the bill surprises you.
