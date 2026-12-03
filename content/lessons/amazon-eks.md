---
slug: amazon-eks
title: "Amazon EKS"
topic: containers
kind: concept
summary: "Kubernetes managed by AWS: what EKS runs for you, what stays yours, the node choices from managed node groups to Auto Mode, and why versions need upgrades."
goal: "Explain the EKS control plane and data plane split, compare managed node groups, Fargate and EKS Auto Mode, and plan for EKS's version support windows."
requires: [containers-on-aws, auto-scaling-groups]
aliases: [amazon-eks-kubernetes]
tags: [eks, kubernetes, containers, auto-mode, node-groups]
related: [containers-on-aws, amazon-ecs-and-fargate, shared-responsibility-model, auto-scaling-groups]
---
## Why you need it

> **Key idea:** EKS is for teams that want **Kubernetes** itself, with AWS running its **hardest part**.

The café runs its API on ECS. A larger company buying the café chain might already run everything
on **Kubernetes**, the open-source container orchestrator, and want the café's API to follow the
same tools and manifests. Running Kubernetes yourself means operating its control plane: the API
server, the scheduler and the `etcd` database that holds the cluster's state. That's demanding work.

**Amazon EKS** (Elastic Kubernetes Service) runs that control plane for you. This lesson explains
what's left on your side. The portal's Kubernetes course teaches Kubernetes itself; here the focus
is what AWS adds.

## Control plane and data plane

> **Key idea:** AWS runs the **control plane**; the **data plane**, the nodes where pods run, is yours unless you hand it over.

A Kubernetes cluster has two halves:

- The **control plane** decides what runs where and stores the cluster's state. In EKS, AWS manages
  it: the components that schedule workloads, integrate with AWS and keep the cluster's data are
  handled for you, and you never see their servers. You talk to it through its API endpoint with
  `kubectl`.
- The **data plane** is the **nodes**: the machines that run your **pods** (Kubernetes' unit of
  one or more containers). Who manages them depends on the node option you choose.

AWS charges for each EKS cluster by the hour, on top of the nodes, because the control plane runs
whether or not your pods do.

## Node options

> **Key idea:** **managed node groups** run EC2 nodes for you, **Fargate** runs pods without nodes, and **EKS Auto Mode** manages the nodes completely.

EKS documents several ways to give a cluster its data plane, and one cluster can mix them:

- **Managed node groups.** EKS creates EC2 instances in your account, inside an Auto Scaling group
  it manages across the zones you choose (lesson 7.3). Creating, updating and terminating nodes is
  one operation, and updates drain nodes first so pods move gracefully. You still choose instance
  types and start each update.
- **AWS Fargate.** Each pod runs in its own isolated environment, with no nodes to manage. A
  **Fargate profile** decides which pods run there. Fargate has limits, such as no DaemonSets, and
  load balancers reach Fargate pods by IP address only.
- **EKS Auto Mode.** EKS manages the nodes as well: it chooses instance types, adds and removes
  nodes as pods need them, patches their operating system, and provides load balancing, storage
  and networking as built-in parts rather than add-ons.
- **Self-managed nodes** and **Hybrid Nodes**, for your own EC2 setups and on-premises machines.

```flow
cp: Control plane | AWS runs it @primary
mng: Managed node groups | EC2, you choose @blue
far: Fargate | one pod per environment @green
auto: Auto Mode | AWS runs the nodes @green
cp -> mng: schedules pods
cp -> far: schedules pods
cp -> auto: schedules pods
```

Auto Mode moves EKS closest to "just run my workloads"; managed node groups give the most choice.
EKS lists Auto Mode with its own pricing, on top of the EC2 instances it launches; managed node
groups have no extra charge beyond those instances.

## Kubernetes versions

> **Key idea:** each Kubernetes version gets **14 months** of standard support in EKS, then **12 months** of paid extended support; then EKS upgrades it **for you**.

Kubernetes releases a new minor version (such as 1.34 or 1.35) a few times a year, and EKS supports
each one for a limited time:

1. **Standard support**: the first 14 months after EKS releases the version.
2. **Extended support**: the next 12 months, for an additional charge per cluster hour. It's on by
   default; you can turn it off.
3. At the end of extended support, EKS **upgrades the control plane automatically** to the oldest
   version still supported.

Upgrading is your job before that happens. EKS updates a control plane **one minor version at a
time** (1.36 to 1.37, never 1.35 to 1.37), so a forgotten cluster needs several steps. After the
control plane, update the nodes to the same version (Auto Mode does the nodes for you). EKS can roll a control plane back to
the previous minor version within 7 days of an in-place upgrade. The version list changes several
times a year, so check EKS's Kubernetes versions page rather than remembering numbers.

> **You might think:** "EKS is managed, so AWS keeps my cluster up to date."
>
> **Actually:** AWS keeps the control plane running and patched within a version. Moving to a new
> Kubernetes version, and testing that your workloads still work, is yours. The automatic upgrade
> at the end of extended support is a safety net, not a plan.

## EKS or ECS for the café

> **Key idea:** EKS pays off when you **already** need Kubernetes; otherwise ECS does the same job with **less to run**.

| | ECS | EKS |
|---|---|---|
| Speaks | AWS APIs, task definitions | Kubernetes APIs, manifests |
| Cluster charge | None | Per cluster hour |
| Upgrades | Nothing to upgrade | A new version yearly or more |
| Portable to other clouds | No | Largely |

The café stays on ECS. If it joined a company that runs Kubernetes everywhere, EKS with Auto Mode
would be the shortest step: the same `kubectl` and manifests the company already uses, with AWS
running both the control plane and the nodes.

## Common mistakes

- **Never upgrading.** Clusters drift into paid extended support, then get upgraded without testing.
- **Choosing EKS for one small service.** The cluster charge and the learning curve outweigh the
  benefit.
- **Expecting Fargate pods to behave like node pods.** No DaemonSets, and IP targets only.
- **Treating "managed" as "no responsibility".** Node updates, workloads, permissions and network
  rules stay yours unless Auto Mode takes over the nodes.

## Recap

- EKS runs the Kubernetes control plane for you and charges per cluster hour.
- Nodes come from managed node groups, Fargate, Auto Mode, self-managed nodes or Hybrid Nodes.
- Auto Mode manages nodes completely; managed node groups give the most choice.
- Versions get 14 months of standard and 12 of paid extended support; upgrades are yours to plan.
- Choose EKS when you already need Kubernetes; ECS otherwise.

**You now know where Kubernetes fits on AWS.** Next, chapter 15 turns to a database without
servers: lesson 15.1 introduces Amazon DynamoDB.
