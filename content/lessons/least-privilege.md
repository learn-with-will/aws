---
slug: least-privilege
title: "Least privilege"
topic: access-for-applications
kind: task
summary: "Give people and programs only what their job needs: narrow actions, resources and conditions, the full evaluation order, and tools that find unused access."
goal: "Write a policy limited by resource and condition, validate it with IAM Access Analyzer, explain the full evaluation order, and read last-accessed information."
requires: [iam-policies, iam-users-and-groups]
api: ["aws accessanalyzer validate-policy", "aws iam create-policy", "aws iam attach-group-policy"]
aliases: [iam-least-privilege]
tags: [iam, least-privilege, conditions, access-analyzer, permissions-boundary]
related: [iam-policies, roles-for-ec2, access-denied, aws-organizations]
---
## Why you need it

> **Key idea:** every permission nobody uses is a permission someone could **misuse**.

The café now has developers. They need to restart the API's servers when something hangs, and the
quick answer is `AdministratorAccess`. But a developer's leaked password, or a mistyped command, then
reaches everything in the account: the database, the backups, the bills. The same goes for programs:
the API needs to read menu photos, not delete buckets.

AWS's best practices call the answer **least privilege**: grant only the permissions required for a
task, by naming the **actions**, the **resources** and the **conditions** under which they're
allowed.

## Narrowing a policy

> **Key idea:** narrow **actions** first, then **resources**, then add **conditions**.

AWS suggests starting with AWS managed policies and moving towards least privilege, because managed
policies are written for everyone and often allow more than you need. Narrowing happens in three
places of a statement (lesson 4.3):

| Element | Too broad | Narrowed |
|---|---|---|
| `Action` | `ec2:*` | Start and stop only |
| `Resource` | `*` | Instances in `eu-west-1` |
| `Condition` | none | Only instances tagged `Project=cafe` |

A **condition key** is a fact about the request that a policy can test. Two useful ones are global,
so they work with almost every service:

- `aws:ResourceTag/Project` is the value of the resource's `Project` tag. It's why every lesson tags
  what it creates.
- `aws:RequestedRegion` is the Region the request is sent to.

This is the developers' policy. Developers can see all instances, but start and stop only the café's:

```json
// dev-start-stop-policy.json
{
  "Version": "2012-10-17",
  "Statement": [
    { "Sid": "SeeInstances", "Effect": "Allow",
      "Action": "ec2:DescribeInstances", "Resource": "*" },
    { "Sid": "StartStopCafeInstances", "Effect": "Allow",
      "Action": ["ec2:StartInstances", "ec2:StopInstances"],
      "Resource": "arn:aws:ec2:eu-west-1:*:instance/*",
      "Condition": { "StringEquals": { "aws:ResourceTag/Project": "cafe" } } }
  ]
}
```

`DescribeInstances` keeps `"Resource": "*"`, because listing actions don't work on one named
resource.

## The full evaluation order

> **Key idea:** an **explicit deny** anywhere wins; then **every** policy type that applies must allow.

Lesson 4.3 covered identity-based and resource-based policies. AWS evaluates up to six kinds of
policy for each request, in this order:

1. **Explicit deny.** A matching `Deny` in any policy ends it: denied.
2. **Organizations policies.** Resource control policies (RCPs) and service control policies (SCPs)
   set the maximum for whole accounts. Your account has none until it joins an organization
   (lesson 22.1).
3. **Resource-based policies.** In the same account, an `Allow` in a bucket policy that names a
   user or role can be enough on its own, even if their identity-based policies say nothing.
4. **Identity-based policies**, on the user, the user's groups or the role.
5. **Permissions boundaries.** A **permissions boundary** is a managed policy set on a user or role
   as its maximum: the entity can do only what both its policies *and* the boundary allow.
6. **Session policies**, passed when a role is assumed by a program.

If a policy type applies but nothing in it allows the request, the result is an implicit deny. A
boundary never grants anything by itself; it only cuts.

> **You might think:** "A permissions boundary is a kind of group: it gives permissions."
>
> **Actually:** a boundary grants nothing. A user whose boundary allows all of S3 but whose policies
> allow nothing can do nothing. Boundaries let you hand out the power to create roles without the
> risk that someone creates a role more powerful than themselves.

## Tools that find too much access

> **Key idea:** **IAM Access Analyzer** checks policies; **last-accessed information** shows what's never used.

- **Policy validation.** IAM Access Analyzer checks a policy against the policy grammar and AWS best
  practices, and reports errors, security warnings and suggestions. It's free and works before the
  policy is attached.
- **External access.** An *external access analyzer* lists resources, such as buckets and roles, that
  someone outside your account can reach. It works per Region and has no charge.
- **Unused access.** An *unused access analyzer* finds roles, keys and permissions that aren't used.
  It's charged for each role and user it analyzes.
- **Policy generation.** Access Analyzer can write a policy from the actions a role really used,
  as recorded in CloudTrail (lesson 17.5).
- **Last-accessed information.** IAM shows when a user, group, role or policy last used each service.
  Recent activity appears within four hours, and the history goes back at least 400 days.

## Try it

You need the AWS CLI signed in as your administrative user. Nothing here costs money.

**Step 1. Validate the policy.** Save `dev-start-stop-policy.json` from above, then:

```bash
aws accessanalyzer validate-policy \
  --policy-type IDENTITY_POLICY \
  --policy-document file://dev-start-stop-policy.json \
  --query 'findings[].[findingType,issueCode]' --output table
```

An empty result means no findings. Change `"ec2:StopInstances"` to `"ec2:StopInstance"` and run it
again: Access Analyzer reports an error for an action that doesn't exist. Change it back.

**Step 2. A group for developers.**

```bash
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
aws iam create-policy \
  --policy-name cafe-dev-start-stop \
  --policy-document file://dev-start-stop-policy.json
aws iam create-group --group-name cafe-developers
aws iam attach-group-policy \
  --group-name cafe-developers \
  --policy-arn "arn:aws:iam::$ACCOUNT_ID:policy/cafe-dev-start-stop"
```

When the café hires a developer, you create their user as in lesson 4.2 and add it to this group.

**Step 3. What has the manager really used?** Last-accessed information comes from a report job:

```bash
JOB=$(aws iam generate-service-last-accessed-details \
  --arn "arn:aws:iam::$ACCOUNT_ID:user/cafe-manager" \
  --query JobId --output text)
aws iam get-service-last-accessed-details --job-id "$JOB" \
  --query 'ServicesLastAccessed[?LastAuthenticated].[ServiceNamespace,LastAuthenticated]' \
  --output table
```

If the job is still running, run the second command again. The table lists the services the
`cafe-manager` user from lesson 4.2 has used, with dates; an empty table means none yet. A service
that never appears over months is a permission to remove.

Keep the group and the policy.

## Common mistakes

- **`"Action": "*"` "until it works".** Find the actions the task needs; Access Analyzer's policy
  generation can help.
- **Conditions on untagged resources.** A tag condition fails for resources without the tag, which
  is safe but confusing. Tag at creation.
- **Treating a boundary as a grant.** It only limits.
- **Never removing access.** Review last-accessed information and unused access regularly.

## Recap

- Least privilege names the actions, resources and conditions a task needs, and nothing more.
- Condition keys such as `aws:ResourceTag/...` and `aws:RequestedRegion` narrow a policy further.
- An explicit deny wins; otherwise every applicable policy type (RCPs and SCPs, resource-based,
  identity-based, boundaries, session policies) must allow.
- A permissions boundary sets a maximum and grants nothing.
- IAM Access Analyzer validates policies and finds external and unused access; last-accessed
  information shows what's never used.

**You now know how to give each person exactly the access their job needs.** Next, lesson 12.2 does
the same for a program: the café API on EC2, with a role instead of keys.
