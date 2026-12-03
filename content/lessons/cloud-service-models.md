---
slug: cloud-service-models
title: "Cloud service models"
topic: cloud-computing
kind: concept
summary: "IaaS, PaaS and SaaS through one question: who looks after what? Serverless at the far end, and where the café's ordering app could run."
goal: "Tell IaaS, PaaS, SaaS and serverless apart by what you still manage, give an AWS example of each, and pick a model for a task."
requires: [cloud-computing]
api: []
aliases: [iaas-paas-saas]
tags: [cloud, iaas, paas, saas, serverless, fundamentals]
related: [cloud-computing, cloud-deployment-models, compute-options, shared-responsibility-model]
---
## Why you need it

> **Key idea:** "use the cloud" can mean renting a **bare server** or a **finished app**; the difference is how much you still **look after**.

The café has decided to use the cloud. But for what, exactly? It could rent a server and install
its ordering app on it, just as it does in the back office. It could hand over only the app's code
and let AWS run it. Or it could stop running some software altogether, and use an online service
instead, as it already does for email.

These are three **service models**. AWS notes that the industry traditionally groups cloud services
as IaaS, PaaS and SaaS, and that each gives you a different level of control, flexibility and
management. This lesson explains each one through a single question: **who looks after what?**

## The layers of an app

> **Key idea:** every app sits on **layers**: hardware, operating system, runtime, app and data.

Whatever the model, the café's ordering app needs the same things to run:

- **Hardware:** servers, disks and network, in a building with power and cooling.
- **Operating system (OS):** the software that runs the computer, such as Linux, kept up to date.
- **Runtime:** the software the app needs, such as Node.js for the café's API.
- **App:** the café's own code.
- **Data:** the menu, the orders, the customers' details.

On-premises, the café looks after every layer itself. Each service model hands some of the bottom
layers to the cloud provider.

| Model | The provider looks after | You look after |
|---|---|---|
| On-premises | Nothing | Everything |
| IaaS | Hardware | OS, runtime, app, data |
| PaaS | Hardware, OS, runtime | App, data |
| SaaS | All of the software | Settings, data |

## Infrastructure as a service (IaaS)

> **Key idea:** **IaaS** rents you the building blocks (computers, storage, networks) and leaves the rest to you.

AWS describes **IaaS** (infrastructure as a service) as "the basic building blocks for cloud IT":
networking, computers (virtual or on dedicated hardware) and storage space. It gives you the most
flexibility and control, and it's the model most like the servers IT teams already know.

Amazon EC2 (lesson 6.2) is IaaS. You get a **virtual server**: a computer that runs as software on
AWS's hardware. You choose its OS, install Node.js and the café's API, and apply updates yourself.
That's the "lift and shift" option: the café's back-office server, moved almost unchanged.

## Platform as a service (PaaS)

> **Key idea:** **PaaS** runs your **app** for you; you don't manage the servers or the OS underneath.

AWS describes **PaaS** (platform as a service) as removing the need to manage the underlying
infrastructure, "usually hardware and operating systems", so you focus on deploying and managing
your app. You stop worrying about buying resources, capacity planning, software maintenance and
patching.

AWS Elastic Beanstalk works this way: you build and upload the app, and it creates the servers,
configures load balancing, sets up health monitoring and scales the environment. The café would
hand over its API code and stop patching Linux.

## Software as a service (SaaS)

> **Key idea:** **SaaS** is a **finished app** that the provider runs; you only use it.

With **SaaS** (software as a service), the provider runs and manages a complete product. AWS's
example is web-based email: you send and receive mail without adding features or maintaining the
servers and operating systems it runs on. You still decide who uses it, how it's set up, and what
data you put in.

The café already uses SaaS: its email and its online accounting are other companies' apps. It
couldn't use SaaS for its own ordering app, because nobody sells the café's own app as a service.

## Serverless

> **Key idea:** **serverless** goes furthest: you hand over code, and you pay only while it **runs**.

**Serverless** services run your code or store your data without you managing any servers. AWS
lists their features as automatic scaling, built-in high availability and pay-for-use billing, with
no capacity planning or patching.

AWS Lambda is the best-known example: you give it a function, and it runs the function when
something happens, such as a request or a file arriving (lesson 8.1). For the café, a nightly sales
report is a good fit: it runs for a moment each night, and costs nothing the rest of the day.

> **You might think:** "Serverless means there are no servers."
>
> **Actually:** the servers are still there; AWS manages them. Lambda's docs say it handles the
> underlying infrastructure, including server maintenance, capacity provisioning, scaling and
> patching, so you can focus on your code.

## Where the café's app could run

> **Key idea:** **more control** means **more work**; pick the model that matches what you need to control.

| Part of the café | A good model | Why |
|---|---|---|
| The API, at first | IaaS (EC2) | Moves the current server unchanged |
| The nightly report | Serverless (Lambda) | Runs a moment a day |
| Email, accounting | SaaS | Nothing to run |

AWS itself notes that it focuses on solutions rather than labels, and that one solution can span
several models. The café's app will mix them. Chapter 6 starts with IaaS, because it's the closest
to what the café knows; later chapters move parts to managed and serverless services.

Handing over layers also hands over part of the security work. Lesson 4.1 shows exactly which part.

## Common mistakes

- **Picking IaaS "to stay in control" of everything.** Control comes with updates, patches and
  repairs you must do yourself.
- **Thinking PaaS or serverless means no work at all.** You still own your code, your data and
  your settings.
- **Treating the labels as strict.** Many AWS services sit between two models; ask what you still
  manage.

## Recap

- An app needs hardware, an OS, a runtime, the app itself and data.
- IaaS rents the building blocks; you manage the OS and up (Amazon EC2).
- PaaS also runs the OS and runtime; you manage the app and data (Elastic Beanstalk).
- SaaS is a finished app the provider runs; you manage settings and data.
- Serverless runs code without servers to manage and charges only while it runs (AWS Lambda).

**You now know the ways to use the cloud and what each leaves to you.** Next, lesson 1.3 explains
where the cloud can run and who owns it.
