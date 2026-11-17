---
slug: containers-on-aws-and-ecr
title: "Containers on AWS and Amazon ECR"
topic: production-architecture
kind: concept
summary: "Package microservices as Docker images and store them securely in Amazon Elastic Container Registry (ECR)."
tags: ['containers', 'docker', 'ecr', 'registries']
related: ['amazon-ecs-and-fargate', 'amazon-eks-kubernetes', 'compute-decision-matrix']
---

> **In one line:** Amazon ECR is a fully managed, secure container registry for storing and managing Docker images in AWS.

## The idea
Containers package application code, system libraries, and runtime dependencies together into an immutable, portable artifact. Unlike virtual machines (which virtualize physical hardware and run full guest operating systems), containers share the host operating system kernel, making them lightweight, fast to boot (seconds), and highly portable.

Deploying containers on AWS begins with **Amazon Elastic Container Registry (Amazon ECR)**:
- A fully managed Docker container registry that makes it easy to store, manage, share, and deploy container images.
- **Integrated Security:** Images are encrypted at rest using AWS KMS and access-controlled using IAM policies. Only authorized developers and CI/CD pipelines can push or pull images.
- **Image Scanning:** Automatically scans container images for software vulnerabilities and Common Vulnerabilities and Exposures (CVEs) upon push using the open-source Clair engine or Amazon Inspector.
- **Cross-Region Replication:** Automatically replicates container images across multiple AWS accounts and Regions to support multi-Region container deployments.

## See it
```bash
# Authenticate your local Docker CLI to your private Amazon ECR registry
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin 123456789012.dkr.ecr.us-east-1.amazonaws.com

# Create an ECR repository with automated image scanning enabled
aws ecr create-repository \
  --repository-name "production-web-app" \
  --image-scanning-configuration scanOnPush=true \
  --encryption-configuration encryptionType=KMS

# Tag and push your local Docker image to ECR
docker tag my-local-app:latest 123456789012.dkr.ecr.us-east-1.amazonaws.com/production-web-app:v1.0
docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/production-web-app:v1.0
```

> **Tip:** Enable ECR Enhanced Scanning powered by Amazon Inspector to automatically detect operating-system and programming-language package vulnerabilities upon push.

## Go deeper
Amazon ECR Lifecycle Policies automate cleaning up old container images. You define rules (e.g. retain only the 30 most recent tagged images and expire untagged images older than 7 days), preventing abandoned build images from accumulating storage charges over time.

Continuous architectural health is evaluated using the AWS Well-Architected Tool directly in the management console. Organizations perform periodic milestones reviews against official AWS lens standards (such as the Serverless Lens, SaaS Lens, or Financial Services Lens), surfacing high-risk issues and generating actionable remediation plans to align with cloud-native best practices.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Pushing container images containing hardcoded AWS access keys or secrets; container layer histories are easily inspected.
- Ignoring ECR image vulnerability scan findings; unpatched libraries in base images introduce critical production security vulnerabilities.

## Remember
- Containers package code and runtime dependencies together, sharing the host OS kernel.
- Amazon ECR is a secure, managed container image registry integrated with IAM and KMS.
- Enable scanOnPush in ECR to automatically detect CVE security vulnerabilities in container images.
