---
slug: cloud-adoption-and-migration
title: "Cloud adoption and migration"
topic: architecture
kind: concept
summary: "Moving a business to the cloud: the six perspectives of the AWS Cloud Adoption Framework, the 7 Rs for each application, and AWS's migration tools."
goal: "Describe the CAF's perspectives and phases, choose one of the 7 Rs for each of the café's old systems, and name the services that move servers and databases."
requires: [cloud-computing, cloud-service-models, aws-well-architected-framework]
aliases: []
tags: [migration, caf, 7-rs, rehost, replatform, dms]
related: [cloud-deployment-models, aws-well-architected-framework, databases-on-aws, storage-on-aws]
---
## Why you need it

> **Key idea:** moving to the cloud changes **people** and **processes**, not just **servers**.

Lesson 1.1 started with a server in the café's back office. This course built the café's new
ordering app on AWS from scratch, but a real business also has old systems: the back-office server
with its database, an accounting program, a file share full of invoices, the till by the door.
Each needs a decision: move it, change it, replace it, or leave it.

And the hard part is rarely technical. Who approves the spending, who learns the new skills, who
answers the phone at night? AWS offers a framework for the organization and a vocabulary for each
application.

## The Cloud Adoption Framework

> **Key idea:** the **AWS CAF** looks at adoption from **six perspectives**, each with its own people.

The **AWS Cloud Adoption Framework** (AWS CAF) groups the capabilities an organization needs into
six **perspectives**. Each has its own stakeholders:

| Perspective | Makes sure that… |
|---|---|
| Business | cloud spending speeds up business outcomes |
| People | culture, skills and roles keep up |
| Governance | risks are managed and benefits measured |
| Platform | the cloud platform is built and scales |
| Security | data and workloads stay confidential, intact, available |
| Operations | services run at the level the business needs |

The first three concern the business side: the owner, the accountant, the staff. The last three
are technical: the developer and whoever keeps the app running. For the café, People means
training the manager to read the cost reports of lesson 22.2; Governance means the budgets and
guardrails of chapter 22.

The CAF also describes the journey in four phases:

1. **Envision:** show how the cloud helps business outcomes, and pick opportunities.
2. **Align:** find capability gaps across the six perspectives and agree a plan.
3. **Launch:** deliver pilots in production and show value step by step.
4. **Scale:** expand the pilots and keep the benefits coming.

The café's ordering app was its pilot. Moving the rest is the scale phase.

## The 7 Rs

> **Key idea:** each application gets **one** of seven **migration strategies**, from "switch it off" to "rebuild it".

AWS's migration guidance lists seven strategies, known as the **7 Rs**. Applied to the café's old
systems:

- **Retire:** decommission or archive it. The file share of old invoices goes to an S3 bucket with
  a lifecycle rule (lesson 9.3), and the share is switched off.
- **Retain:** keep it where it is, for now. The till depends on hardware by the door with no cloud
  equivalent; it stays.
- **Rehost** ("lift and shift"): move it to AWS without changing it. The back-office server becomes
  an EC2 instance with the same operating system and software.
- **Relocate:** move many servers at once to a cloud version of the same platform, or move
  resources to another VPC, Region or account, without buying new hardware or changing the apps.
- **Repurchase** ("drop and shop"): replace it with another product, often SaaS. The old
  accounting program is replaced by an online accounting service.
- **Replatform** ("lift, tinker and shift"): move it with some optimization. The back-office
  database moves to Amazon RDS (lesson 10.2) instead of an EC2 instance, so AWS patches it.
- **Refactor** (re-architect): change the architecture to use cloud-native features, driven by a
  strong business need to scale or move faster. The ordering app, built for AWS from the start, is
  what refactoring leads to.

> **You might think:** "Moving to the cloud means rewriting everything as cloud-native."
>
> **Actually:** rewriting is the slowest and most expensive strategy. Many organizations rehost
> first to leave the data center, then replatform or refactor the applications where it pays off.
> Some systems are best retired; a few should stay.

## Migration services

> **Key idea:** **AWS Transform MGN** moves **servers**; **AWS DMS** moves **databases**.

AWS has services for each kind of move:

- **AWS Transform MGN**, called AWS Application Migration Service until June 2026, rehosts
  physical, virtual and cloud servers on EC2. It replicates the source server's disks continuously
  at block level, so the final switch, the **cutover**, typically takes minutes.
- **AWS Database Migration Service** (AWS DMS) migrates databases into AWS or between engines. It
  can do a one-time copy or keep replicating changes until you switch over; **DMS Schema
  Conversion** converts the schema when the engine changes, for example from SQL Server to
  PostgreSQL.
- **AWS DataSync** copies files and objects, such as the invoice share, into S3 or EFS (lesson 9.1).
- **AWS Transform** plans and runs larger migrations with AI agents, from discovery to waves of
  servers. AWS recommends it in place of **AWS Migration Hub**, which closed to new customers on
  7 November 2025.

The café's plan, then: retire the file share with DataSync, rehost the back-office server with
MGN for a quick exit from the cupboard, replatform its database to RDS with DMS, repurchase the
accounting, and retain the till.

## Common mistakes

- **Treating migration as only a technical project.** The CAF's business perspectives decide
  whether it succeeds.
- **Refactoring everything first.** Rehost or replatform to move, then improve where it pays.
- **Forgetting to retire.** Every system you switch off is one you don't migrate, secure or pay for.
- **One strategy for all.** Choose per application.

## Recap

- The AWS CAF views adoption from six perspectives: business, people, governance, platform,
  security and operations.
- Its journey runs through four phases: envision, align, launch and scale.
- The 7 Rs: retire, retain, rehost, relocate, repurchase, replatform and refactor.
- AWS Transform MGN rehosts servers; AWS DMS migrates databases; DataSync moves files.
- AWS Transform replaces Migration Hub for new migration projects.

**You now know how a business plans its move to AWS.** Next, lesson 24.3 starts the final project:
the café's production infrastructure, as code.
