---
slug: compute-options
title: "Compute options"
topic: amazon-ec2
kind: concept
summary: "Where the café's API could run on AWS: virtual servers, functions, containers or a managed platform, how to choose, and the path this track takes."
goal: "Name AWS's main compute services, say what each one manages for you, choose one with a few questions, and explain why the course starts with EC2."
requires: [cloud-service-models, shared-responsibility-model]
aliases: [compute-decision-matrix]
tags: [compute, ec2, lambda, containers, elastic-beanstalk, lightsail]
related: [ec2-instances, aws-lambda, containers-on-aws, shared-responsibility-model]
---
## Why you need it

> **Key idea:** "running code on AWS" has **several answers**, and each one leaves **different work** to you.

The café's ordering app is a small Node.js API: it answers `GET /menu` and will soon take orders.
In the back office it ran on one server. On AWS, the same code could run on a virtual server you
look after, as a function that AWS starts on demand, in a container, or on a platform that hides
the servers completely.

AWS calls these **compute** services: the ones that run your code. Picking one is the first real
decision of this track, so this lesson lays out the choices before lesson 6.2 launches the first
server.

## Virtual servers

> **Key idea:** **Amazon EC2** gives you a whole virtual server: the most **control**, and the most **work**.

**Amazon EC2** (Elastic Compute Cloud) rents you **instances**: virtual servers in an AWS data
center. You pick the operating system image, the size, the disks and the network, and from then on
the server is yours to run: updates, the Node.js version, the service that keeps the API running.
Lesson 4.1 put EC2 on the IaaS side of the shared responsibility model for exactly this reason.

Around EC2 sit a few helpers:

- **EC2 Auto Scaling** adds and removes instances as load changes (lesson 7.3).
- **EC2 Image Builder** builds and updates server images for you.
- **Amazon Lightsail** bundles a small server, storage, DNS and a load balancer behind one simple
  console. It suits a blog or a small shop site; it offers fewer choices than EC2.

## Functions

> **Key idea:** **AWS Lambda** runs your code **when something happens**, with no server for you to see.

**AWS Lambda** is AWS's serverless compute service. You upload code, and Lambda runs it, scales it
and patches the operating system and runtime under it. AWS's compute decision guide now lists three
forms of it:

- **Event functions**, the classic Lambda function under its new name: a handler that receives an
  event (a file upload, a queue message, a schedule), does its work and returns. The café's
  nightly sales report fits here (lessons 8.2 and 8.3).
- **Web functions**, which run an ordinary web server, such as the café's own `node:http` API,
  without Lambda-specific code. Each environment can serve many requests at once. Lesson 8.5 runs
  the café API this way.
- **MicroVMs**, isolated environments that keep their state, built for running code that users or
  AI agents write. The café doesn't need them.

You pay per request and for the compute your code uses, and nothing while nobody calls it.

## Containers

> **Key idea:** a **container** packs the app with everything it needs; AWS can **run** and **scale** containers for you.

A **container image** bundles the API, Node.js and its libraries into one package that runs the same
everywhere. AWS offers several ways to run containers:

- **Amazon ECS**, AWS's own service that starts, stops and places containers.
- **Amazon EKS**, managed Kubernetes, for teams that already use Kubernetes.
- **AWS Fargate**, which runs ECS or EKS containers without EC2 instances for you to manage.
- **Amazon ECS Express Mode**, which creates a Fargate service, a load balancer and auto scaling
  from just a container image.

Chapter 14 covers containers. **AWS App Runner**, which used to fill the "just give it my container"
role, stopped accepting new customers in 2026; AWS points new users to ECS Express Mode.

## Managed platforms

> **Key idea:** **Elastic Beanstalk** takes your code and builds the servers around it.

**AWS Elastic Beanstalk** takes application code (Node.js, Python, Java, .NET and others, or a
Docker image) and creates the EC2 instances, load balancer and scaling for you. You still see those
resources in your account, but Beanstalk manages them. Its platforms now run on Amazon Linux 2023;
platforms based on Amazon Linux 2 were retired in August 2026.

## Choosing

> **Key idea:** ask **how the code receives work**, **how much control** you need, and **how much you want to manage**.

AWS's guide weighs the workload type, performance needs, processor architecture and how your code
receives work. For a small team, three questions get you most of the way:

```flow
start: The café's code | what does it do? @neutral
ev: Event function | Lambda (8.1) @green
web: Web API | many choices @primary
ec2: EC2 + Auto Scaling | full control (6.2, 7.3) @blue
ctr: ECS, Fargate | containers (14.3) @blue
wf: Web function | Lambda (8.5) @green
start -> ev: reacts to events
start -> web: answers HTTP
web -> ec2: need the server
web -> ctr: have an image
web -> wf: least to manage
```

| Service | You manage | Good for |
|---|---|---|
| EC2 | OS, runtime, app, scaling setup | Full control, anything that runs on a server |
| Elastic Beanstalk | App code and settings | Classic web apps without building infrastructure |
| ECS on Fargate | Container image, task settings | Containerized services |
| Lambda | Function code | Events, schedules, APIs with uneven traffic |
| Lightsail | A simple server | Small sites with a fixed monthly bundle |

> **You might think:** "Serverless is always cheaper, so start there."
>
> **Actually:** it depends on the traffic. Lambda costs nothing while idle, which suits a café
> that's closed at night. An API that's busy all day can cost less on a server that's always on.
> Lesson 8.1 shows how Lambda charges; lesson 6.4 does the same for EC2.

## The path this track takes

> **Key idea:** the course starts with **EC2**, because every other option **hides** what EC2 shows.

The café could run its API on Lambda web functions tomorrow. This track still starts with EC2:
launching one server (6.2), choosing its size and disk (6.3) and its price (6.4), then putting a
load balancer and Auto Scaling in front (chapter 7). Once you've seen the servers, ports, health
checks and scaling, the managed options in lesson 8.5 and chapter 14 make sense: you'll know what
they do for you. The Track 2 project (13.3) runs the API on EC2 behind a load balancer.

## Common mistakes

- **Choosing by fashion.** Start from how the code is called and what you want to manage.
- **Forgetting the shared responsibility line.** On EC2, patching is yours; on Lambda, it isn't.
- **Starting new work on a closed or retired option**, such as App Runner or Amazon Linux 2.
- **Mixing many compute services in one small app.** Each one is another thing to learn and watch.

## Recap

- EC2 gives you whole virtual servers: most control, most work.
- Lambda runs code on demand as event functions, web functions or MicroVMs.
- ECS, EKS and Fargate run containers; ECS Express Mode replaces App Runner for new users.
- Elastic Beanstalk and Lightsail hide most infrastructure behind a simpler service.
- Choose by how the code receives work, how much control you need and what you'll manage.

**You now know where the café's API could run on AWS.** Next, lesson 6.2 launches it on an EC2
instance.
