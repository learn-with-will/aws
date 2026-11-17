---
slug: ec2-instance-profiles-and-metadata
title: "Instance Profiles and IMDSv2"
topic: compute-ec2
kind: technique
summary: "Grant EC2 instances secure AWS access via IAM instance profiles and query IMDSv2 metadata safely."
tags: ['instance-profile', 'imdsv2', 'metadata', 'iam']
related: ['iam-roles-and-sts', 'ec2-virtual-servers', 'security-groups-vs-nacls']
---

> **In one line:** Instance profiles securely pass IAM roles to EC2, while IMDSv2 protects instance metadata from SSRF attacks.

## The idea
Applications running on EC2 frequently need to access other AWS services, such as reading an S3 bucket or writing to a DynamoDB table. Embedding secret access keys inside code or configuration files is a dangerous security flaw.

The secure solution combines **IAM Roles** and the **Instance Metadata Service (IMDS)**:
- **IAM Instance Profile:** A container that attaches an IAM role directly to an EC2 instance.
- **Instance Metadata:** Internal data about the instance (instance ID, private IP, AMI ID, security groups) exposed at the non-routable link-local IPv4 address: `http://169.254.169.254/latest/meta-data/`.
- When an IAM role is attached, the AWS SDK on the instance queries this metadata endpoint to obtain short-lived, automatically rotated STS credentials.

**IMDSv1 vs IMDSv2:**
IMDSv1 used simple unauthenticated HTTP GET requests, making it vulnerable to Server-Side Request Forgery (SSRF) web attacks. **IMDSv2** mitigates this by requiring a session-oriented token retrieved via an HTTP PUT request with a `X-aws-ec2-metadata-token-ttl-seconds` header.

## See it
```bash
# Step 1: Securely obtain a session token valid for 6 hours (21600 seconds) in IMDSv2
TOKEN=$(curl -s -X PUT "http://169.254.169.254/latest/api/token" \
  -H "X-aws-ec2-metadata-token-ttl-seconds: 21600")

# Step 2: Query instance metadata using the authenticated session token
curl -s -H "X-aws-ec2-metadata-token: $TOKEN" \
  http://169.254.169.254/latest/meta-data/instance-id

# Step 3: Inspect temporary security credentials provided by the attached IAM role
curl -s -H "X-aws-ec2-metadata-token: $TOKEN" \
  http://169.254.169.254/latest/meta-data/iam/security-credentials/EC2S3ReadOnlyRole
```

> **Tip:** Enforce IMDSv2 account-wide or per-instance using AWS CLI by configuring `--metadata-options HttpTokens=required`.

## Go deeper
The link-local address `169.254.169.254` is defined by RFC 3927. Because it is non-routable, traffic between an EC2 instance and the metadata service never traverses the public internet or external VPC routers. It communicates directly with the local host hypervisor.

Production compute architectures increasingly leverage mixed instance Auto Scaling groups that dynamically blend On-Demand, Savings Plans, and diversified Spot instance pools across multiple Availability Zones. This strategy maximizes availability while lowering overall compute costs by up to 70%, with automated capacity rebalancing proactively replacing Spot instances prior to two-minute reclamation warnings.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Allowing IMDSv1 on internet-facing web servers leaves the door open for attackers to steal temporary instance credentials via SSRF bugs.
- Instance metadata is accessible by any user or local process on the machine unless local iptables firewall rules restrict access.

## Remember
- Instance profiles attach IAM roles to EC2 instances, eliminating hardcoded access keys.
- Instance metadata is accessed locally via the non-routable link-local address 169.254.169.254.
- IMDSv2 protects credentials against SSRF vulnerabilities by requiring a session token via HTTP PUT.
