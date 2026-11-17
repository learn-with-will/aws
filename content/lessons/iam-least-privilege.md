---
slug: iam-least-privilege
title: "Least Privilege and Policy Evaluation"
topic: security-and-iam
kind: pattern
summary: "Apply least privilege principles and understand how AWS evaluates default deny and explicit deny."
tags: ['least-privilege', 'evaluation-logic', 'iam', 'security']
related: ['iam-policies-and-json', 'iam-identities', 'defense-in-depth-on-aws']
---

> **In one line:** IAM enforces a default deny policy: an action is permitted only when an explicit Allow exists and no explicit Deny applies.

## The idea
The foundational rule of cloud access control is the **Principle of Least Privilege**: grant users and applications only the minimum permissions required to perform their specific job tasks, and nothing more.

When an identity makes an API request to AWS, the IAM authorization engine evaluates all applicable policies following strict decision logic:
1. **Default Deny:** By default, all requests are implicitly denied. If no policy mentions the requested action and resource, the request is denied.
2. **Explicit Allow:** If an identity-based, resource-based, or permission boundary policy explicitly allows the action, the evaluation state transitions to allowed.
3. **Explicit Deny Trumps Everything:** If even a single applicable policy contains an explicit `"Effect": "Deny"` matching the request, the request is **immediately and permanently denied**, overriding any number of explicit allows.

Understanding that **Explicit Deny always wins** allows security administrators to enforce non-negotiable boundaries, such as blocking all actions unless MFA is active or restricting access to approved IP addresses.

## See it
```text
API Request Submitted
        │
        ▼
Is there an EXPLICIT DENY? ──── YES ──► Access DENIED (Deny always wins)
        │
       NO
        ▼
Is there an EXPLICIT ALLOW? ─── NO ───► Access DENIED (Default Deny)
        │
       YES
        ▼
Access GRANTED
```

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "EnforceTLSRequestsOnly",
      "Effect": "Deny",
      "Action": "s3:*",
      "Resource": "arn:aws:s3:::my-secure-bucket/*",
      "Condition": {
        "Bool": {
          "aws:SecureTransport": "false"
        }
      }
    }
  ]
}
```

> **Tip:** Use IAM Access Analyzer to review unused permissions and generate refined, least-privilege policies based on actual CloudTrail activity.

## Go deeper
IAM Access Analyzer uses automated mathematical reasoning to review resource-based policies attached to S3 buckets, KMS keys, and IAM roles. It continuously flags any resource accessible from outside your AWS account or organization, alerting security teams to accidental public exposures.

## Watch out
- Granting administrative managed policies like AdministratorAccess to developers out of convenience.
- Assuming that adding an Allow statement will grant access when a Service Control Policy (SCP) or boundary has an explicit Deny.

## Remember
- IAM starts with an implicit Default Deny for all API calls.
- An action is allowed only if an applicable policy explicitly allows it.
- An explicit Deny statement permanently overrides any and all Allow statements.
