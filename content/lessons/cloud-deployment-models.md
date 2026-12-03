---
slug: cloud-deployment-models
title: "Cloud deployment models"
topic: cloud-computing
kind: concept
summary: "Public, private, hybrid and multicloud: where the cloud runs, who owns it, when each makes sense, and which path the café takes."
goal: "Tell public, private, hybrid and multicloud deployments apart, give a reason to choose each, and describe the café's path from on-premises to AWS."
requires: [cloud-computing, cloud-service-models]
api: []
aliases: []
tags: [cloud, public-cloud, private-cloud, hybrid-cloud, multicloud, fundamentals]
related: [cloud-computing, cloud-service-models, amazon-web-services, cloud-adoption-and-migration]
---
## Why you need it

> **Key idea:** service models say **what** you hand over; deployment models say **where** it runs and **who owns** it.

Lesson 1.2 asked how much of the café's app it wants to look after. A second question is where the
app should run. In AWS's data centers only? In the back office, as today? In both, for a while? Or
with two cloud providers at once?

AWS's overview of its cloud describes these choices as **deployment models**. Each one suits
different needs, and most organizations, the café included, pass through more than one as they
move. This lesson explains the four you'll hear about: public, private, hybrid and multicloud.

## Public cloud

> **Key idea:** in a **public cloud**, a provider owns and runs the hardware, and many customers **share** it.

In a **public cloud**, a third-party cloud provider such as AWS manages the computing resources.
You don't buy, own or maintain data centers and servers; you use services as you need them. Customers
share the provider's hardware: AWS's own example is one physical server hosting virtual servers for
several organizations, each kept separate from the others.

AWS's whitepaper calls an app that runs entirely there a **cloud** deployment: all parts of the app
run in the cloud, either built there or moved from existing servers. This is where the café is
heading. Its menu page, its API and its database will all run on AWS by the end of Track 2.

Sharing hardware doesn't mean sharing data. Later chapters show how each customer's resources stay
apart: accounts (lesson 2.2), permissions (chapter 4) and private networks (chapter 11).

## Private cloud

> **Key idea:** a **private cloud** is cloud-style infrastructure for **one organization only**.

A **private cloud** is a cloud computing environment dedicated to a single organization; AWS notes
it's also called an internal or corporate cloud. It uses the same ideas as a public cloud: hardware
is pooled with **virtualization** (software that splits one physical computer into several virtual
ones) and handed out on request through management software.

A private cloud can sit in your own data center, or a third party can run it for you. AWS's
whitepaper is clear about the trade-off for the on-premises kind: it "doesn't provide many of the
benefits of cloud computing", but some organizations want it for dedicated resources. You still buy
the hardware up front, keep it running and plan its capacity.

For a café with one back-office server, a private cloud would mean all of the old problems plus
the work of building a cloud platform.

> **You might think:** "A private cloud is the only safe place for sensitive data."
>
> **Actually:** AWS notes that some organizations *believe* they need one for security or
> regulations, while public clouds offer their own security, compliance and governance tools. The
> rules your data must follow decide this, not the label; lesson 4.1 explains what AWS secures and
> what you do.

## Hybrid cloud

> **Key idea:** a **hybrid cloud** connects your own **on-premises** systems with a **public cloud**.

AWS describes a **hybrid** deployment as connecting infrastructure and apps between cloud resources
and existing resources that are not in the cloud, most often your own on-premises systems. Reasons
AWS gives:

- **Keeping older systems** running next to new cloud apps.
- **Handling peaks:** on-premises apps can use cloud resources when traffic spikes beyond what the
  data center can handle.
- **Moving in steps:** going from on-premises to the cloud gradually instead of all at once.

The last one is the café's case. For a few weeks, the back-office server keeps taking orders while
the new version runs on AWS for testing. The café is hybrid until the switch, then all cloud.

## Multicloud

> **Key idea:** **multicloud** means using **two or more** cloud providers at once.

**Multicloud** is using services from more than one cloud provider: for example, a database from one
and load balancers from another, or different teams on different providers. AWS lists common
reasons: apps already built for another provider, existing contracts, teams' existing skills, and
companies joining after a merger.

It comes with costs AWS also lists. Each provider has its own tools, dashboards, APIs and security
controls, so the work is harder to manage, harder to secure consistently and harder to connect.

Multicloud and hybrid are easy to mix up. **Hybrid** joins your own infrastructure with a public
cloud; **multicloud** joins several public clouds. An organization can be both.

## Choosing a model

> **Key idea:** pick the model from your **needs**: data rules, existing systems and the skills you have.

| Model | Choose it when |
|---|---|
| Public cloud | You want to stop running hardware |
| Private cloud | You need dedicated hardware |
| Hybrid | Some systems stay on-premises |
| Multicloud | You already depend on two providers |

The café has one small server, no IT team and no existing cloud contracts, so it takes the simplest
path: a short hybrid phase during the move, then public cloud with one provider, AWS. Lesson 24.2
covers migration strategies in more depth.

## Common mistakes

- **Calling any on-premises server a private cloud.** A private cloud pools resources and hands them
  out on request; a single server doesn't.
- **Mixing up hybrid and multicloud.** Hybrid includes your own data center; multicloud means
  several providers.
- **Choosing multicloud "to be safe" from the start.** It doubles the tools, skills and security work.
- **Staying hybrid by accident.** Plan when the old system will be switched off.

## Recap

- A public cloud is run by a provider and shared by many customers; a cloud deployment runs
  entirely there.
- A private cloud is cloud-style infrastructure for one organization only.
- A hybrid cloud connects your on-premises systems with a public cloud, often during a move.
- Multicloud uses two or more cloud providers, at the price of more complexity.
- The café goes hybrid briefly, then runs fully on AWS.

**You now know where the cloud can run and which path the café takes.** Next, lesson 2.1 introduces
the provider it chose: Amazon Web Services.
