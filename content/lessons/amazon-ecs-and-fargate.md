---
slug: amazon-ecs-and-fargate
title: "Amazon ECS and Serverless Fargate"
topic: production-architecture
kind: tool
summary: "Run containerized tasks on Amazon ECS with EC2 capacity or serverless compute with AWS Fargate."
tags: ['ecs', 'fargate', 'containers', 'serverless']
related: ['containers-on-aws-and-ecr', 'amazon-eks-kubernetes', 'compute-decision-matrix']
---

> **In one line:** Amazon ECS orchestrates containers, running on EC2 instances or serverless compute via AWS Fargate.

## The idea
Running containers in production requires an orchestrator to manage task placement, auto-scaling, health checks, and service discovery. **Amazon Elastic Container Service (Amazon ECS)** is AWS's highly scalable, high-performance container orchestration service.

ECS architecture primitives:
- **Task Definition:** A declarative JSON blueprint describing one or more containers (Docker image URI, CPU/memory limits, port mappings, environment variables, IAM task roles).
- **Task:** An instantiated, running instance of a Task Definition.
- **Service:** Maintains a specified desired count of running tasks, integrating with an Application Load Balancer to replace failed containers automatically.
- **Cluster:** A logical grouping of tasks and services.

**Launch Types:**
- **EC2 Launch Type:** You manage the underlying EC2 instances. You configure instance types, patch the OS, and manage cluster capacity. Offers maximum low-level control.
- **AWS Fargate Launch Type (Serverless Containers):** You manage **zero virtual servers**. AWS manages the underlying compute infrastructure. You simply specify CPU and memory at the task level, and Fargate launches isolated containers in seconds. You pay strictly for the vCPU and memory consumed while your container executes.

## See it
| Feature | ECS on EC2 | ECS on AWS Fargate (Serverless) |
|---|---|---|
| Server Management | Customer manages EC2 instances, OS patching | **Zero servers** (100% managed by AWS) |
| Scaling Unit | Scale EC2 instances + scale tasks | Scale tasks directly in seconds |
| Pricing Model | Pay for running EC2 instances (even if empty) | Pay strictly for vCPU & RAM consumed by tasks |
| Control Level | Full OS access, custom AMI, local daemon | No OS access (pure container runtime) |

```bash
# Run a serverless container task on AWS Fargate in a public subnet
aws ecs run-task \
  --cluster "ProductionCluster" \
  --launch-type FARGATE \
  --task-definition "WebAppTask:1" \
  --count 2 \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-public1a-id],securityGroups=[sg-web-id],assignPublicIp=ENABLED}"
```

## Go deeper
With the `awsvpc` networking mode on AWS Fargate, every single running container task receives its own dedicated Elastic Network Interface (ENI) and private IPv4 address inside your VPC. This allows tasks to have dedicated Security Groups, enabling granular network segmentation between microservices.

Continuous architectural health is evaluated using the AWS Well-Architected Tool directly in the management console. Organizations perform periodic milestones reviews against official AWS lens standards (such as the Serverless Lens, SaaS Lens, or Financial Services Lens), surfacing high-risk issues and generating actionable remediation plans to align with cloud-native best practices.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Confusing the ECS Task Execution Role (used by ECS agent to pull ECR images and send logs) with the ECS Task Role (used by your application code to call AWS APIs).
- Fargate is not suitable for workloads requiring privileged Docker access or GPU acceleration; use EC2 launch type for specialized hardware.

## Remember
- Amazon ECS is a managed container orchestrator managing Task Definitions, Tasks, and Services.
- AWS Fargate runs containers serverlessly, eliminating EC2 server management and OS patching.
- In awsvpc mode, each container task receives its own dedicated private IP and Security Group.
