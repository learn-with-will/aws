---
slug: iam-roles
title: "IAM roles"
topic: identity-and-access
kind: concept
summary: "Permissions without a person or a stored key: a role, its trust policy and permissions policy, and the temporary credentials AWS STS hands out."
goal: "Explain what a role is, read a trust policy and a permissions policy, describe temporary credentials, and say who assumes roles and why."
requires: [iam-users-and-groups, iam-policies]
api: ["aws iam create-role", "aws iam put-role-policy"]
aliases: [iam-roles-and-sts]
tags: [iam, roles, sts, temporary-credentials, trust-policy]
related: [iam-policies, roles-for-ec2, github-actions-and-aws, aws-organizations]
---
## Why you need it

> **Key idea:** programs need permissions too, and a **stored key** is the worst way to give them.

The café's API will run on an EC2 instance and read menu photos from S3. To do that, it has to send
signed requests to AWS, as a principal with permissions. The quick fix would be an IAM user with an
access key, pasted into the API's configuration. That key never expires, it sits in a file on a
server, and sooner or later someone copies it to a laptop or a Git repository (lesson 13.2 tells that
story).

AWS's answer is an **IAM role**: an identity for whoever needs it, with no password and no access
keys at all.

## What a role is

> **Key idea:** a role has **permissions** like a user, but **no long-term credentials**; you **assume** it and get **temporary** ones.

An IAM role is an identity in your account with permission policies, just like an IAM user. The
differences, in AWS's own description:

- A role isn't tied to one person. It's meant to be **assumed** by anyone (or anything) that's
  allowed to.
- A role has no password and no access keys. Assuming it gives you **temporary security
  credentials** for a **role session**.

The credentials come from **AWS STS** (Security Token Service). They work like access keys with two
differences: they're generated when someone asks for them, never stored with the role, and they
expire, after anything from a few minutes to several hours. Once expired, AWS rejects them. Nobody
has to rotate or revoke them, and a copied set is useless soon after.

## Two policies on every role

> **Key idea:** the **trust policy** says **who** may assume the role; the **permissions policy** says **what** the role may do.

A role always has two kinds of policy:

- The **trust policy** is a resource-based policy (lesson 4.3) attached to the role itself. Its
  `Principal` names who may assume the role, and its action is `sts:AssumeRole`.
- One or more **permissions policies** are ordinary identity-based policies: everything you learned
  about `Effect`, `Action` and `Resource` applies.

This trust policy lets the EC2 service assume the role on behalf of instances:

```json
// trust-policy.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "Service": "ec2.amazonaws.com" },
      "Action": "sts:AssumeRole"
    }
  ]
}
```

`ec2.amazonaws.com` is a **service principal**, the name AWS uses for a service. And this
permissions policy lets whoever holds the role read the menu photos, and nothing else:

```json
// photos-read-policy.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::cafe-photos-7f3a/menu/*"
    }
  ]
}
```

Creating the role from these files takes two commands, the second adding the permissions policy as
an inline policy:

```bash
aws iam create-role \
  --role-name cafe-api-role \
  --assume-role-policy-document file://trust-policy.json \
  --tags Key=Project,Value=cafe
aws iam put-role-policy \
  --role-name cafe-api-role \
  --policy-name read-menu-photos \
  --policy-document file://photos-read-policy.json
```

Lesson 12.2 creates this role for real and attaches it to the café's instance. You don't need to run
the commands now.

## Assuming a role

> **Key idea:** the trust policy is checked **when the role is assumed**; the permissions policy on **every request** after that.

Here's what happens when the café's API reads a photo:

```sequence
@steps
actor e: EC2 | for the café API @neutral
actor s: AWS STS | temporary credentials @primary
actor b: S3 | cafe-photos-7f3a @blue
e -> s: assume cafe-api-role
note s: trust policy: ec2 allowed? yes
s -> e: credentials (they expire)
e -> b: GetObject menu/latte.jpg
note b: permissions policy: allowed
```

The API never sees a long-term secret. The credentials on the instance are updated automatically
before they expire, and the AWS SDK can fetch fresh ones for the program, so nobody manages keys.
Lesson 12.2 shows where on the instance they come from.

## Who assumes roles

> **Key idea:** **services**, **people** and **outside systems** can all assume roles, if the trust policy lets them.

AWS lists who can assume a role:

- **AWS services** that run your code, such as EC2 and Lambda (lessons 12.2 and 8.2), or that act on
  your resources, such as S3 copying objects between buckets. A role for a service is a **service
  role**. Some services create their own **service-linked roles**, which they own; you can view them
  but not edit their permissions.
- **IAM users**, in the same account or another one. In the console this is called switching role.
  Roles assumed by people have a **maximum session duration** between 1 and 12 hours (1 hour unless
  you change it).
- **Other roles**, called role chaining; such sessions last at most one hour.
- **Users from an outside identity provider**, through SAML 2.0 or OpenID Connect. GitHub Actions
  uses OpenID Connect to deploy to AWS without any stored key (lesson 19.1), and IAM Identity
  Center gives people roles in many accounts (lesson 22.1).

> **You might think:** "A role is just a group for programs."
>
> **Actually:** a group only gives permissions to users who already have their own credentials.
> Nobody signs in as a group. A role is an identity of its own: it can be assumed, and assuming it
> *creates* the credentials.

## Common mistakes

- **Access keys in code or config files.** Use a role wherever the code runs on AWS.
- **A trust policy that trusts too much.** It decides who can become the role; keep its `Principal`
  narrow. AWS doesn't allow a wildcard (`*`) inside an ARN in a trust policy's principal.
- **Forgetting one of the two policies.** A role with only a trust policy can be assumed but can do
  nothing; one with only permissions can't be assumed by anyone.
- **Confusing a service role with a service-linked role.** You manage the first; the service owns
  the second.

## Recap

- A role is an identity with permissions and no long-term credentials.
- Assuming a role returns temporary credentials from AWS STS that expire on their own.
- The trust policy says who may assume the role; permissions policies say what it may do.
- Services, IAM users, other roles and outside identity providers can assume roles.
- Roles replace stored access keys for code that runs on AWS, and for deployments from outside.

**You now know how AWS gives permissions to programs without keys.** Next, chapter 5 turns to money:
lesson 5.1 explains how AWS pricing works.
