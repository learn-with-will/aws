---
slug: amazon-eks-kubernetes
title: "Amazon EKS Managed Kubernetes"
topic: production-architecture
kind: tool
summary: "Operate enterprise Kubernetes clusters with AWS-managed control planes and scalable worker node groups."
tags: ['eks', 'kubernetes', 'k8s', 'orchestration']
related: ['amazon-ecs-and-fargate', 'containers-on-aws-and-ecr', 'compute-decision-matrix']
---

> **In one line:** Amazon EKS runs managed Kubernetes control planes natively integrated with AWS networking and security.

## The idea
**Amazon Elastic Kubernetes Service (Amazon EKS)** is a managed Kubernetes service that makes it easy to run Kubernetes on AWS and on-premises without needing to install, operate, and maintain your own Kubernetes control plane.

EKS architecture:
- **Managed Control Plane:** AWS automatically runs and scales the Kubernetes control plane instances (API server, etcd database) across multiple Availability Zones to ensure high availability. AWS handles control plane upgrades, backups, and repairs.
- **Worker Nodes (Data Plane):** The compute capacity that executes your Kubernetes Pods. You have three operational options:
  1. **Managed Node Groups:** Automated EC2 instance provisioning and lifecycle management via the EKS console and API.
  2. **AWS Fargate for EKS:** Serverless compute for Kubernetes; each Pod runs in its own dedicated, isolated microVM without managing node pools.
  3. **Self-Managed Nodes:** Custom EC2 instances launched using your own custom AMIs.
- **Native AWS Integration:** EKS integrates Kubernetes natively with AWS networking (Amazon VPC CNI assigns native VPC private IPs directly to Pods) and security (IAM Roles for Service Accounts - IRSA).

## See it
```bash
# Create an Amazon EKS managed Kubernetes cluster using eksctl CLI
eksctl create cluster \
  --name "production-k8s" \
  --region us-east-1 \
  --nodegroup-name standard-workers \
  --node-type t4g.medium \
  --nodes 3

# Configure local kubectl client to communicate with the EKS cluster
aws eks update-kubeconfig --region us-east-1 --name production-k8s

# Verify running Kubernetes worker nodes
kubectl get nodes -o wide
```

> **Tip:** Use AWS Load Balancer Controller and Karpenter alongside EKS to automate ingress management and dynamic, just-in-time worker node autoscaling.

## Go deeper
**IAM Roles for Service Accounts (IRSA)** maps AWS IAM roles directly to individual Kubernetes Service Accounts via OpenID Connect (OIDC). Instead of granting permissions to the entire EC2 worker node, specific Pods receive fine-grained temporary STS credentials to access AWS services (e.g. S3, DynamoDB) based on least privilege.

Continuous architectural health is evaluated using the AWS Well-Architected Tool directly in the management console. Organizations perform periodic milestones reviews against official AWS lens standards (such as the Serverless Lens, SaaS Lens, or Financial Services Lens), surfacing high-risk issues and generating actionable remediation plans to align with cloud-native best practices.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Amazon EKS charges an hourly control plane fee per active cluster ($0.10/hour), unlike Amazon ECS which has zero orchestrator fees.
- Kubernetes introduces significant operational complexity; if your team lacks Kubernetes expertise, Amazon ECS is substantially simpler to operate.

## Remember
- Amazon EKS runs highly available, certified-conformant Kubernetes control planes across multiple AZs.
- VPC CNI assigns native VPC private IP addresses directly to Kubernetes Pods.
- IAM Roles for Service Accounts (IRSA) provides granular least-privilege AWS access to specific Pods.
