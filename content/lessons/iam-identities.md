---
slug: iam-identities
title: "IAM Users, Groups, and Roles"
topic: security-and-iam
kind: concept
summary: "Manage human and machine identities with IAM users, administrative groups, and temporary roles."
tags: ['iam', 'users', 'groups', 'roles']
related: ['iam-policies-and-json', 'iam-least-privilege', 'iam-roles-and-sts']
---

> **In one line:** IAM manages authentication and authorization using users for people, groups for collections, and roles for temporary credentials.

## The idea
**AWS Identity and Access Management (IAM)** is the global control plane that governs who can sign in (authentication) and what permissions they have (authorization) across your AWS account.

IAM defines three core identity constructs:
- **IAM User:** Represents an individual person or service requiring long-term access. A user can have console credentials (username and password) and up to two programmatic access keys (Access Key ID and Secret Access Key). AWS now strongly recommends **IAM Identity Center (SSO)** for human workforce users instead of standalone IAM users.
- **IAM User Group:** A collection of IAM users. Groups cannot be used to sign in and cannot be referenced as identity principals in policies. Instead, groups make permission management scalable: attaching a policy (such as `BillingAccess`) to a group grants those permissions to every user added to that group.
- **IAM Role:** An identity with specific permissions that is **not** associated with a specific person or long-term credential. Instead, trusted entities (such as an EC2 instance, Lambda function, or external identity provider) dynamically assume the role to receive short-lived, temporary security credentials via AWS STS.

## See it
| Identity Construct | Permanent Credentials | Can Be Assumed | Typical Use Case |
|---|---|---|---|
| IAM User | Yes (Password / Access Keys) | No | Legacy human access or long-lived external services |
| IAM Group | None (no credentials) | No | Attaching shared permissions to multiple team members |
| IAM Role | None (temporary STS tokens only) | Yes | Applications on EC2/Lambda, cross-account access, SSO |

```bash
# Create an IAM group for developers
aws iam create-group --group-name Developers

# Attach an AWS managed policy to the group
aws iam attach-group-policy \
  --group-name Developers \
  --policy-arn arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess

# Create a user and add them to the group
aws iam create-user --user-name alice
aws iam add-user-to-group --group-name Developers --user-name alice
```

## Go deeper
IAM is a globally replicated service. When you create or update an IAM user, group, role, or policy, the changes are propagated across all AWS Regions worldwide within seconds. There is no Region selector for IAM in the AWS console.

In enterprise production environments, organizations implement Permission Boundaries alongside Service Control Policies (SCPs) to set the maximum permissions that identity administrators can delegate. This ensures that even privileged developers cannot escalate their own permissions or bypass mandatory security controls, establishing an immutable baseline of administrative guardrails.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Creating long-term IAM access keys for applications running on EC2 or Lambda; always use IAM roles instead.
- Attaching inline policies directly to individual users; attach managed policies to groups for consistent management.

## Remember
- IAM Users represent individual identities with long-term passwords or access keys.
- IAM Groups allow batch assignment of permissions across multiple team members.
- IAM Roles provide temporary credentials for services, applications, and cross-account access.
