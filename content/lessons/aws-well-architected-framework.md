---
slug: aws-well-architected-framework
title: "AWS Well-Architected Framework"
topic: architecture
kind: concept
summary: "Six pillars of questions to ask about any AWS workload, the café's answers so far, the trade-offs between pillars, and the Well-Architected Tool."
goal: "Name the six pillars and what each asks, apply their design principles to the café, weigh trade-offs, and run a review in the Well-Architected Tool."
requires: [high-availability, cost-optimization]
aliases: [well-architected-framework-overview, the-six-pillars-of-architecture, architectural-trade-offs]
tags: [well-architected, pillars, architecture, trade-offs, review]
related: [high-availability, cost-optimization, cloud-adoption-and-migration, project-cafe-in-production]
---
## Why you need it

> **Key idea:** "Is it built well?" needs **questions**, not opinions; the framework supplies them.

The café's app runs on AWS, and the owner asks a fair question: is it any good? Is it safe, will it
stay up, does it cost too much? Without a shared yardstick, the answer depends on who you ask.

AWS's answer is the **AWS Well-Architected Framework**: a consistent set of best practices and
questions for evaluating any architecture, built from AWS's experience with many customers. It
doesn't tell you which services to use. It tells you what to ask, so you find the weak spots
before your customers do.

## Six pillars

> **Key idea:** the framework rests on **six pillars**; each is a lens on the same workload.

The framework names six **pillars**. Each has its own design principles and questions. In AWS's
words, and as a question for the café:

| Pillar | The café's question |
|---|---|
| Operational excellence | Can we deploy, watch and improve it safely? |
| Security | Are data, systems and access protected? |
| Reliability | Does it keep working, and recover when it doesn't? |
| Performance efficiency | Does it stay fast as demand changes? |
| Cost optimization | Does each order cost as little as it can? |
| Sustainability | Does it use no more resources than it needs? |

- **Operational excellence** is the ability to support development, run workloads effectively,
  gain insight into their operations and keep improving: monitoring (chapter 17), infrastructure
  as code (chapter 18), deployments (chapter 19).
- **Security** protects data, systems and assets: IAM (chapters 4 and 12), encryption and threat
  detection (chapter 21).
- **Reliability** is a workload performing its intended function correctly and consistently when
  expected: Multi-AZ, backups and recovery (chapter 23).
- **Performance efficiency** is using computing resources efficiently as demand and technology
  change: right instance types, caching with CloudFront (chapter 20).
- **Cost optimization** is running systems that deliver business value at the lowest price point
  (lesson 22.2).
- **Sustainability** is reducing energy consumption and increasing efficiency, by getting the most
  out of the resources you provision and minimizing the total you need.

## Design principles

> **Key idea:** each pillar has **design principles**: short rules that point the same way as its questions.

Each pillar starts from a handful of principles. The reliability pillar's, for example:

- **Automatically recover from failure.** Watch measures of the business, such as orders per
  minute, and run automation when they break a threshold.
- **Test recovery procedures.** Use automation to simulate failures and check that recovery works
  (lesson 23.2's restore drill).
- **Scale horizontally.** Replace one large resource with several small ones, so a single failure
  hurts less: two API instances instead of one big one.
- **Stop guessing capacity.** Monitor demand and add or remove resources automatically (Auto
  Scaling, lesson 7.3).
- **Manage change through automation.** Change infrastructure with automation that can be tracked
  and reviewed (CloudFormation, chapter 18).

The cost optimization pillar adds principles such as **adopt a consumption model** (pay only for
what you use) and **analyze and attribute expenditure** (the cost allocation tags of lesson 22.2).
Notice how often the same practices appear under different pillars: automation and measurement
serve almost all of them.

## Trade-offs

> **Key idea:** you **can't** maximize every pillar at once; trade **on purpose**, per environment.

The pillars pull against each other. The framework says it plainly: you make trade-offs between
pillars based on your business context. In development you might accept less reliability to save
cost and resources; for a mission-critical system you might pay more for reliability.

The café has already made such trades:

- A Multi-AZ database in production (reliability) costs twice a single instance (cost).
- The development copy stays in one zone and sleeps at night (cost and sustainability over
  reliability).
- A pilot light rather than active/active in Frankfurt (lesson 23.3): a longer recovery time
  accepted for a much smaller bill.

> **You might think:** "A well-architected workload scores perfectly on every pillar."
>
> **Actually:** a well-architected workload has made its trade-offs **knowingly** and written them
> down. A perfect score on every pillar usually means an unnecessary bill.

## The Well-Architected Tool

> **Key idea:** the **Well-Architected Tool** turns the questions into a **review**, a list of **risks** and an **improvement plan**.

The **AWS Well-Architected Tool**, in the console, runs a review:

1. You define a **workload**: a name, the Regions and accounts, the environment.
2. You answer the framework's questions, pillar by pillar, by ticking the best practices you
   follow.
3. The tool lists **high risk issues** (HRIs) and **medium risk issues** (MRIs), and builds an
   **improvement plan** from the best practices you're missing.
4. You save a **milestone**, fix things, review again, and compare milestones over time.

The **AWS Well-Architected Framework Lens** is applied to every workload. More **lenses** add
questions for a kind of workload, such as Serverless Applications, SaaS or Generative AI from the
**Lens Catalog**, or a **custom lens** with your own questions. Lesson 24.4 reviews the café's
production app against the six pillars.

## Common mistakes

- **Reviewing once.** A review is a snapshot; review again after big changes.
- **Treating it as a checklist to pass.** The value is in the risks it finds, not in the ticks.
- **Hiding trade-offs.** Write down why a risk is accepted, so the next person knows.
- **Forgetting sustainability.** Idle resources waste energy as well as money.

## Recap

- The Well-Architected Framework gives questions and best practices to evaluate any workload.
- Its six pillars: operational excellence, security, reliability, performance efficiency, cost
  optimization and sustainability.
- Each pillar has design principles, such as reliability's "automatically recover from failure".
- Pillars trade against each other; make the trades on purpose, per environment.
- The Well-Architected Tool turns a review into risks, an improvement plan and milestones.

**You now know how to judge an AWS architecture against AWS's own yardstick.** Next, lesson 24.2
steps back to the start of the journey: adopting the cloud and migrating to it.
