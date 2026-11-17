---
slug: shared-responsibility-by-service
title: "Shared Responsibility Across Services"
topic: security-and-iam
kind: concept
summary: "Observe how responsibility shifts between IaaS virtual servers, PaaS platforms, and Serverless."
tags: ['shared-responsibility', 'iaas', 'paas', 'serverless']
related: ['shared-responsibility-model', 'ec2-virtual-servers', 'serverless-computing-principles']
---

> **In one line:** Customer security responsibility decreases as you move from IaaS to managed databases and serverless architectures.

## The idea
The boundary line of the Shared Responsibility Model is not static—it shifts dynamically depending on the tier of service you choose to deploy:

- **Infrastructure Services (IaaS, e.g. Amazon EC2, Amazon EBS):** You retain the highest level of responsibility. While AWS manages the underlying physical host and hypervisor, you must install security patches on the guest operating system, update software runtimes, manage storage volumes, and configure instance-level firewalls.
- **Container and Managed Services (PaaS, e.g. Amazon RDS, AWS Elastic Beanstalk):** AWS assumes responsibility for the operating system, database engine installation, automated minor version patching, and hardware replication. Your responsibility shifts to database user authentication, schema design, network access rules, and query optimization.
- **Abstracted / Serverless Services (e.g. AWS Lambda, Amazon S3, Amazon DynamoDB):** AWS manages the entire execution infrastructure, OS patching, capacity scaling, and high availability across multiple data centers. You only manage customer data, access policies (IAM and bucket policies), and application code logic.

Choosing serverless architectures offloads significant operational security burden onto AWS, allowing engineering teams to focus strictly on business logic and least-privilege access rules.

## See it
| Service Category | Example Services | AWS Manages | Customer Manages |
|---|---|---|---|
| IaaS | EC2, EBS, VPC | Physical hardware, hypervisor, facilities | Guest OS, software patches, firewall rules, data |
| Managed (PaaS) | RDS, OpenSearch | OS patching, DB engine maintenance, backups | DB users, connection security, schema, data |
| Serverless / SaaS | Lambda, S3, DynamoDB | Entire runtime, OS, scaling, high availability | IAM permissions, bucket policies, data, code |

```bash
# On EC2 (IaaS), you must update and patch the guest OS manually or via automation:
sudo dnf upgrade --security -y

# On RDS (Managed), you simply specify preferred maintenance windows for automated OS/engine patching:
aws rds modify-db-instance \
  --db-instance-identifier my-prod-db \
  --preferred-maintenance-window "Sun:03:00-Sun:04:00" \
  --auto-minor-version-upgrade
```

## Go deeper
With AWS Fargate (serverless container compute for ECS and EKS), the host operating system, Docker daemon, and underlying EC2 instances are managed and patched by AWS. Customers are only responsible for the container image filesystem, installed libraries, application binaries, and task IAM roles.

In enterprise production environments, organizations implement Permission Boundaries alongside Service Control Policies (SCPs) to set the maximum permissions that identity administrators can delegate. This ensures that even privileged developers cannot escalate their own permissions or bypass mandatory security controls, establishing an immutable baseline of administrative guardrails.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Believing serverless services require no security management; you remain entirely responsible for IAM policies and input validation.
- Neglecting maintenance windows on Amazon RDS; major database upgrades may require testing and manual execution.

## Remember
- Customer responsibility is highest with IaaS services like Amazon EC2.
- Managed database services like RDS handle operating system patching and automated maintenance.
- Serverless services like Lambda abstract all server and OS management away from the customer.
