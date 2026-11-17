---
slug: compute-decision-matrix
title: "Compute Decision Matrix: EC2 vs Containers vs Lambda"
topic: production-architecture
kind: pattern
summary: "Select optimal compute engines by evaluating control, scaling speed, execution duration, and architectural fit."
tags: ['compute-matrix', 'ec2', 'ecs', 'lambda']
related: ['amazon-ecs-and-fargate', 'ec2-virtual-servers', 'serverless-computing-principles']
---

> **In one line:** Choose EC2 for OS control, ECS/EKS for standardized microservices, and Lambda for event-driven serverless code.

## The idea
AWS offers diverse compute options. Selecting the appropriate compute engine requires balancing management control, scaling characteristics, operational overhead, and workload patterns:

- **Choose Amazon EC2 when:**
  - You require full administrative control over the underlying operating system (kernel modules, custom filesystems, specific OS configurations).
  - Your application runs legacy software that cannot be containerized.
  - You require continuous, long-running batch processing or specialized hardware (custom GPUs, massive RAM instances).
  - Workloads have predictable, steady-state resource consumption where Reserved Instances maximize savings.
- **Choose Containers (Amazon ECS or Amazon EKS) when:**
  - You run microservice architectures requiring consistent local development and production environments.
  - You need portability across cloud providers or hybrid on-premises data centers (especially with EKS).
  - Tasks execute longer than 15 minutes or require custom container networking.
  - **Fargate** is ideal if you want containers without managing EC2 worker nodes.
- **Choose AWS Lambda when:**
  - Workloads are **event-driven** (triggered by S3 uploads, DynamoDB streams, HTTP API calls, or cron schedules).
  - Traffic is variable, bursty, or unpredictable with periods of zero activity (pay-for-value).
  - Total task execution duration is well under the 15-minute limit.
  - You prioritize minimum operational management overhead.

## See it
| Decision Metric | Amazon EC2 | Containers (ECS / EKS) | AWS Lambda |
|---|---|---|---|
| Management Level | High (manage OS, patches, networking) | Medium (manage container images / tasks) | Low (pure business logic code) |
| Scaling Unit | Virtual Machine (Minutes) | Container Task / Pod (Seconds) | Concurrent Request (Milliseconds) |
| Execution Limit | Unlimited (continuous) | Unlimited (continuous) | **15 minutes per invocation** |
| Idle Cost | Full hourly rate while running | Full rate (EC2) or task rate (Fargate) | **$0.00** (zero cost when idle) |
| Portability | Lowest (tied to AMI/hypervisor) | High (standard Docker container) | Low (vendor-specific serverless event model) |

```bash
# Summary command: list all active compute instances across models in your account
aws lambda list-functions --query "Functions[*].FunctionName" --output table
aws ecs list-tasks --cluster ProductionCluster --output table
aws ec2 describe-instances --filters "Name=instance-state-name,Values=running" --output table
```

## Go deeper
Modern enterprise architectures blend all three compute models: static web assets serve from S3/CloudFront; unpredictable REST APIs execute on AWS Lambda; core long-running microservices run on ECS Fargate; and legacy backend databases or machine learning clusters operate on Amazon EC2.

Continuous architectural health is evaluated using the AWS Well-Architected Tool directly in the management console. Organizations perform periodic milestones reviews against official AWS lens standards (such as the Serverless Lens, SaaS Lens, or Financial Services Lens), surfacing high-risk issues and generating actionable remediation plans to align with cloud-native best practices.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Forcing continuous 24/7 high-throughput streaming workloads into Lambda; at steady high scale, EC2 or ECS Fargate is often significantly cheaper.
- Containerizing monolithic legacy applications without refactoring state management and externalized storage.

## Remember
- EC2 provides maximum low-level operating system control and hardware configuration flexibility.
- Containers on ECS or EKS provide portability, rapid scaling, and standardized packaging for microservices.
- AWS Lambda delivers zero-management, pay-per-use event-driven compute with a 15-minute execution limit.
