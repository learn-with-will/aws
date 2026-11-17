---
slug: iaas-paas-saas
title: "IaaS, PaaS, and SaaS Models"
topic: cloud-foundations
kind: concept
summary: "Compare Infrastructure, Platform, and Software as a Service across management control levels."
tags: ['iaas', 'paas', 'saas', 'service-models']
related: ['cloud-computing-essentials', 'shared-responsibility-model', 'cloud-deployment-models']
---

> **In one line:** IaaS gives raw infrastructure building blocks, PaaS provides managed deployment platforms, and SaaS delivers finished software applications.

## The idea
Cloud services are categorized into three primary service models based on how much of the underlying technology stack is managed by the cloud provider versus the customer:

- **Infrastructure as a Service (IaaS):** Provides raw computing, storage, and networking building blocks. You manage the operating system, security patches, installed runtimes, and application code. AWS handles the physical hardware, hypervisors, and data centers. Example: Amazon EC2 and Amazon VPC.
- **Platform as a Service (PaaS):** Removes the need to manage operating systems, server hardware, and runtime environments. You simply deploy your application code and configuration, while AWS handles provisioning, patching, scaling, and load balancing. Example: AWS Elastic Beanstalk and AWS App Runner.
- **Software as a Service (SaaS):** Delivers a complete, end-user application run and managed entirely by the service provider. You consume the software without managing any underlying infrastructure, operating systems, or code. Examples: AWS Organizations, Amazon QuickSight, and Microsoft 365.

Choosing between IaaS, PaaS, and SaaS is a direct trade-off between architectural control and administrative overhead. Startups and modern engineering teams increasingly favor PaaS and serverless to accelerate time-to-market.

## See it
| Layer in Stack | On-Premises | IaaS (e.g. EC2) | PaaS (e.g. Beanstalk) | SaaS (e.g. QuickSight) |
|---|---|---|---|---|
| Application | You manage | You manage | You manage | Provider manages |
| Data & Access | You manage | You manage | You manage | Provider manages |
| Runtime & Middleware | You manage | You manage | Provider manages | Provider manages |
| Operating System | You manage | You manage | Provider manages | Provider manages |
| Virtualization | You manage | Provider manages | Provider manages | Provider manages |
| Physical Hardware | You manage | Provider manages | Provider manages | Provider manages |

```bash
# With IaaS (EC2), you choose the OS and launch a virtual server manually
aws ec2 run-instances \
  --image-id ami-0c55b159cbfafe1f0 \
  --instance-type t4g.nano \
  --count 1

# Check the instance state
aws ec2 describe-instances --filters "Name=instance-type,Values=t4g.nano"
```

## Go deeper
As you move from IaaS toward PaaS and SaaS, you surrender low-level architectural control in exchange for increased development velocity, automated patching, and reduced administrative burden. Serverless architectures build upon the PaaS model by abstracting servers entirely and billing per execution millisecond.

When evaluating cloud adoption at scale, enterprise teams implement Landing Zones through AWS Control Tower. A well-architected multi-account structure establishes automated Guardrails, centralizes security logging into dedicated audit accounts, and isolates development, staging, and production environments across independent billing and failure domains to ensure compliance and operational safety.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Choosing IaaS means your team is strictly responsible for OS security patches, firewall configuration, and runtime updates.
- PaaS platforms can introduce vendor lock-in if their deployment artifacts and runtime configurations rely on proprietary conventions.

## Remember
- IaaS gives maximum architectural control by providing virtualized hardware and operating systems.
- PaaS abstracts infrastructure so developers focus solely on writing and deploying application code.
- SaaS delivers complete, fully managed applications consumed directly by end users.
