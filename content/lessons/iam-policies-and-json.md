---
slug: iam-policies-and-json
title: "IAM Policy Structure in JSON"
topic: security-and-iam
kind: api
summary: "Master the structure of IAM JSON policies: Version, Effect, Action, Resource, and Condition."
tags: ['iam', 'json', 'policies', 'permissions']
related: ['iam-identities', 'iam-least-privilege', 'iam-roles-and-sts']
---

> **In one line:** IAM policies are JSON documents defining permissions through Version, Effect, Action, Resource, and Condition blocks.

## The idea
Permissions in AWS are explicitly defined using **IAM Policies** written in JavaScript Object Notation (JSON). An IAM policy document contains one or more permission statements that determine whether API calls are allowed or denied.

Every standard IAM policy statement contains five foundational elements:
- **Version:** Always specify `"2012-10-17"`. This defines the syntax version of the policy language. Never use the current calendar date.
- **Statement (array):** Contains individual permission blocks, each with an optional `Sid` (Statement ID).
- **Effect:** Either `"Allow"` or `"Deny"`.
- **Action:** The specific service API operations affected (such as `"s3:GetObject"`, `"ec2:RunInstances"`, or `"dynamodb:*"`).
- **Resource:** The Amazon Resource Name (ARN) identifying the specific target resources (such as `"arn:aws:s3:::my-bucket/*"`).
- **Condition (optional):** Specifies constraints under which the policy applies, such as requiring MFA (`"aws:MultiFactorAuthPresent": "true"`), restricting IP ranges (`aws:SourceIp`), or enforcing TLS encryption.

## See it
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowS3ReadWithMFA",
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::production-reports-2026",
        "arn:aws:s3:::production-reports-2026/*"
      ],
      "Condition": {
        "Bool": {
          "aws:MultiFactorAuthPresent": "true"
        }
      }
    }
  ]
}
```

```bash
# Create the managed policy using the AWS CLI
aws iam create-policy \
  --policy-name ReadProductionReports \
  --policy-document file://policy.json
```

> **Tip:** Test complex policy logic using the IAM Policy Simulator before attaching policies to production roles or users.

## Go deeper
AWS supports two broad types of policies: **Identity-based policies** (attached to IAM users, groups, or roles) and **Resource-based policies** (attached directly to resources like S3 bucket policies or KMS key policies). Resource-based policies include an additional mandatory `Principal` element specifying who is granted access.

## Watch out
- Using wildcards ("Action": "*", "Resource": "*") in production grants full administrator privileges and violates security standards.
- Forgetting that S3 bucket-level actions (s3:ListBucket) require the bucket ARN, while object actions (s3:GetObject) require the bucket ARN with a trailing /*.

## Remember
- IAM policies are JSON documents specifying Version, Effect, Action, Resource, and Condition.
- The policy Version must always be specified as "2012-10-17".
- Action names follow the service:operation format, and resources are identified by their unique ARN.
