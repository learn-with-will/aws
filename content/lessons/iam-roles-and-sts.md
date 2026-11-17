---
slug: iam-roles-and-sts
title: "IAM Roles and Temporary STS Credentials"
topic: security-and-iam
kind: technique
summary: "Eliminate hard-coded long-term keys using IAM roles and AWS Security Token Service (STS)."
tags: ['roles', 'sts', 'temporary-credentials', 'security']
related: ['iam-identities', 'iam-policies-and-json', 'ec2-instance-profiles-and-metadata']
---

> **In one line:** IAM roles provide temporary, automatically rotated credentials through the AWS Security Token Service (STS).

## The idea
Storing static long-term access keys on virtual servers, code repositories, or local laptops is one of the leading causes of cloud security breaches. **IAM Roles** solve this risk by eliminating long-term credentials entirely.

An IAM role is designed to be assumed by trusted entities for a limited time:
- **AssumeRole API:** When an authorized principal assumes a role, the **AWS Security Token Service (STS)** generates temporary security credentials consisting of an Access Key ID, a Secret Access Key, and a Security Token.
- **Automatic Expiration:** STS credentials are valid for a configurable duration (from 15 minutes up to 12 hours) and expire automatically.
- **Trust Policy vs Permissions Policy:** An IAM role has two policies attached:
  - **Trust Policy (Who can assume it):** Specifies the trusted principal (e.g. `"Service": "ec2.amazonaws.com"` or a specific external AWS account).
  - **Permissions Policy (What can be done):** Defines the actions and resources permitted once the role is assumed.

Attaching an IAM role to an EC2 instance via an **Instance Profile** allows software running on the instance to access AWS services seamlessly without saving a single secret key to disk.

## See it
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "TrustPolicyForEC2",
      "Effect": "Allow",
      "Principal": {
        "Service": "ec2.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
```

```bash
# Create an IAM role with the EC2 trust policy
aws iam create-role \
  --role-name EC2S3ReadOnlyRole \
  --assume-role-policy-document file://trust-policy.json

# Attach S3 read-only permissions to the role
aws iam attach-role-policy \
  --role-name EC2S3ReadOnlyRole \
  --policy-arn arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess
```

> **Tip:** In cross-account role assumption scenarios, always enforce an `sts:ExternalId` condition to prevent the "confused deputy" vulnerability.

## Go deeper
Cross-account access relies heavily on IAM roles. Instead of creating redundant IAM users in multiple accounts, users in Account A assume an IAM role in Account B. For third-party SaaS integrations, trust policies require an **External ID** parameter to prevent the "confused deputy" vulnerability.

## Watch out
- Hardcoding AWS access keys inside container Dockerfiles or application config files; attach roles to compute instances instead.
- Allowing overly broad principals (e.g. "Principal": "*") in trust policies without strict conditions.

## Remember
- IAM roles provide temporary, automatically expiring security credentials via STS.
- Trust policies dictate which principals are authorized to assume the role.
- Instance profiles attach IAM roles directly to EC2 virtual servers, eliminating static keys.
