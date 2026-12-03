---
slug: containers-on-aws
title: "Containers on AWS"
topic: containers
kind: concept
summary: "Where a container image runs on AWS: ECS or EKS to manage it, Fargate or EC2 to run it, Express Mode as the short path, and what happened to App Runner."
goal: "Explain what ECS and EKS do, choose between Fargate and EC2 capacity, place ECS Express Mode, App Runner and Lightsail, and pick a home for the café image."
requires: [compute-options, application-load-balancers]
aliases: []
tags: [containers, ecs, eks, fargate, express-mode]
related: [compute-options, amazon-ecr, amazon-ecs-and-fargate, amazon-eks]
---
## Why you need it

> **Key idea:** a container image runs the same **everywhere**, but something still has to **start**, **place** and **replace** it.

The café's developer has packaged the API as a **container image**: the code, Node.js and its
libraries in one file that runs the same on a laptop and in the cloud. On one computer, `docker run`
is enough. In production, someone has to decide which machine runs each copy, restart a copy that
crashes, keep two copies in two zones, and register them with a load balancer.

That job is called **container orchestration**. AWS offers two orchestrators and two kinds of
machines to run containers on, plus a few shortcuts. This lesson sorts them out before lesson 14.2
stores the café image and lesson 14.3 runs it.

## Two orchestrators

> **Key idea:** **Amazon ECS** is AWS's own orchestrator; **Amazon EKS** runs **Kubernetes** for you.

- **Amazon ECS** (Elastic Container Service) is AWS's own orchestrator. You describe the containers
  in a **task definition**, and an ECS **service** keeps the number of copies you asked for
  running, replaces failed ones and registers them with a load balancer. It's built into AWS:
  IAM roles, CloudWatch Logs and load balancers work with it directly. AWS's pricing page says
  there's no additional charge for ECS orchestration; you pay for what runs your containers.
- **Amazon EKS** (Elastic Kubernetes Service) runs **Kubernetes**, the open-source orchestrator, and
  manages its control plane for you. You describe workloads with Kubernetes manifests and `kubectl`,
  the same way you would on any Kubernetes cluster. Each EKS cluster is charged by the hour on top
  of what runs your containers. Lesson 14.4 looks closer.

Both do the same basic job. The difference is the language you speak: ECS speaks AWS, EKS speaks
Kubernetes.

## Two kinds of capacity

> **Key idea:** **Fargate** runs each task on capacity AWS manages; **EC2 capacity** runs tasks on instances you look after.

An orchestrator decides *what* runs; containers still need CPU and memory somewhere:

- **AWS Fargate** is serverless capacity. You give each task a CPU and memory size, and AWS finds
  the machine, patches it and isolates it: on Fargate, a task doesn't share its kernel, CPU, memory
  or network interface with another task. There are no instances in your account.
- **EC2 instances** in your account join the cluster. You choose the instance types and keep them
  updated, as in chapter 6, and in return get every instance type, GPUs included, and Savings Plans
  or Spot prices.

ECS adds a third choice, **ECS Managed Instances**: EC2 instances of the types you need, which AWS
provisions, patches and scales for you. For EKS the equivalents are lesson 14.4's managed node
groups and EKS Auto Mode.

```flow
img: Café image | in Amazon ECR (14.2) @neutral
ecs: Amazon ECS | AWS's orchestrator @primary
eks: Amazon EKS | managed Kubernetes @blue
far: Fargate | no instances to manage @green
ec2: EC2 capacity | your instances @amber
img -> ecs: task definition
img -> eks: Kubernetes manifest
ecs -> far: launch type
ecs -> ec2: capacity provider
eks -> ec2: node groups
```

> **You might think:** "Fargate is a third orchestrator, next to ECS and EKS."
>
> **Actually:** Fargate doesn't decide what runs. It's capacity that ECS (and EKS) run containers on,
> so the café's service is "ECS on Fargate".

## Shortcuts

> **Key idea:** **ECS Express Mode** builds the whole stack from one image; **App Runner** is closed to new customers.

Setting up an ECS service by hand means a cluster, a task definition, roles, security groups, a load
balancer and scaling. Lesson 14.3 does it once so you see the parts. AWS also offers shorter paths:

- **Amazon ECS Express Mode** needs only a container image, a task execution role and an
  infrastructure role. From one command, `aws ecs create-express-gateway-service`, ECS creates a
  Fargate service, an Application Load Balancer with HTTPS, auto scaling, monitoring and the
  networking, all in your account where you can see and change them. Express Mode itself has no
  extra charge; you pay for those resources.
- **AWS App Runner** used to be the "just give it my image" service. AWS closed it to new customers
  in 2026; existing customers keep it, but it gets no new features, and AWS's migration guide points
  to ECS Express Mode.
- **Amazon Lightsail container services** run a container on Lightsail's simple bundles, for small
  sites that want a fixed price more than AWS's full feature set.

## Choosing for the café

> **Key idea:** without Kubernetes skills, choose **ECS on Fargate**; choose **EKS** when the team **already** runs Kubernetes.

A few questions settle it:

| Question | If yes |
|---|---|
| Does the team already run Kubernetes? | EKS |
| Do you need GPUs or special instance types? | EC2 or Managed Instances |
| Should one command build everything? | ECS Express Mode |
| Otherwise | ECS on Fargate |

The café has one small API, no Kubernetes experience and nobody who wants to patch servers. It
chooses **ECS on Fargate**: lesson 14.3 builds it by hand behind `cafe-alb`, then shows the Express
Mode command that does the same in one step. The portal's Docker course explains how images are
built; this chapter starts from a finished one.

## Common mistakes

- **Starting with EKS "because everyone uses Kubernetes".** It's more to learn and run, and the
  cluster has its own hourly charge.
- **Choosing App Runner for a new project.** It's closed to new customers.
- **Thinking Fargate means "no configuration".** You still set CPU, memory, networking and roles.
- **Treating containers as a security boundary on shared EC2 instances.** AWS's ECS docs say
  plainly that they aren't; Fargate isolates each task.

## Recap

- Orchestration starts, places and replaces containers; ECS and EKS are AWS's two orchestrators.
- Fargate runs tasks without instances in your account; EC2 capacity gives full choice and work.
- ECS Express Mode builds a Fargate service with a load balancer from one image and two roles.
- App Runner is closed to new customers; Lightsail containers suit small, fixed-price sites.
- The café runs its image on ECS with Fargate.

**You now know where a container can run on AWS.** Next, lesson 14.2 stores the café's image in
Amazon ECR.
