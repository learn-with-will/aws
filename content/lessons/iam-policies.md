---
slug: iam-policies
title: "IAM policies"
topic: identity-and-access
kind: concept
summary: "Read and write the JSON that decides every request: Effect, Action, Resource and Condition, the policy types, and why an explicit deny always wins."
goal: "Read an IAM policy statement by statement, write one for the café, tell managed, inline and resource-based policies apart, and predict AWS's decision."
requires: [iam-users-and-groups, aws-cli]
api: ["aws iam create-policy", "aws iam attach-group-policy"]
aliases: [iam-policies-and-json]
tags: [iam, policies, json, permissions, authorization]
related: [iam-users-and-groups, iam-roles, least-privilege, access-denied]
---
## Why you need it

> **Key idea:** a **policy** is a JSON document that lists what is **allowed** or **denied**.

Lesson 4.2 gave the café's people their own IAM users and put them in groups. A user with no
permissions can sign in but do nothing else: every request is refused. Permissions come from
**policies**.

The café's staff should upload new menu photos, and they should never delete one. That's two rules,
and this lesson writes them as a policy. On the way, you'll learn to read the policies AWS gives
you, and to predict what AWS will decide before you press Enter.

## A policy, statement by statement

> **Key idea:** each **statement** says: **Allow** or **Deny** these actions on these resources, under these conditions.

Here is the policy for the staff. The bucket name ends in a random suffix, because S3 bucket names
are global (chapter 9 creates the bucket):

```json
// menu-editor-policy.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ListMenuFolder",
      "Effect": "Allow",
      "Action": "s3:ListBucket",
      "Resource": "arn:aws:s3:::cafe-photos-7f3a",
      "Condition": { "StringLike": { "s3:prefix": ["menu/*"] } }
    },
    {
      "Sid": "ReadAndUploadMenuPhotos",
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:PutObject"],
      "Resource": "arn:aws:s3:::cafe-photos-7f3a/menu/*"
    },
    {
      "Sid": "NeverDeletePhotos",
      "Effect": "Deny",
      "Action": "s3:DeleteObject",
      "Resource": "arn:aws:s3:::cafe-photos-7f3a/*"
    }
  ]
}
```

Read it from the top:

- **`Version`** is the version of the policy *language*, not a date you choose. AWS's docs say to
  always set it to `2012-10-17`, the current one; without it, newer features such as policy
  variables don't work.
- **`Statement`** is a list of rules. **`Sid`** (statement ID) is an optional label; it helps
  people, not AWS.
- **`Effect`** is `Allow` or `Deny`, spelled exactly like that: the value is case-sensitive.
- **`Action`** names API operations as `service:Action`. `s3:PutObject` is the upload call
  behind the console button and the CLI command. Wildcards work: `s3:*Object` matches every S3
  action that ends in `Object`.
- **`Resource`** names what the actions apply to, by **ARN** (Amazon Resource Name), the full
  name of any AWS resource (its shape is below).
- **`Condition`** (optional) adds "only when …". Here, listing is allowed only when the request
  asks for keys starting with `menu/`.

An ARN has this shape:

```text
arn:partition:service:region:account-id:resource
```

The partition is `aws` in the standard Regions. S3 buckets have no Region or account in their ARN,
hence the three colons in `arn:aws:s3:::`.

Notice the two resources. Listing is an action on the **bucket** (`…:::cafe-photos-7f3a`), while
reading and uploading act on **objects** inside it (`…/menu/*`). Mixing them up is the most common
reason a correct-looking S3 policy fails.

## Where policies live

> **Key idea:** **identity-based** policies go on users, groups and roles; **resource-based** policies go on the resource.

The policy above is **identity-based**: you attach it to an identity (a user, a group or a role)
and it says what *that identity* may do. AWS offers three kinds:

| Kind | Who writes it | Reusable? |
|---|---|---|
| AWS managed | AWS | Yes, any identity |
| Customer managed | You | Yes, any identity |
| Inline | You | No, one identity only |

**AWS managed** policies cover common jobs, such as `ReadOnlyAccess` for the café's manager in
lesson 4.2. You can't edit them, and AWS updates them when services gain new actions. A
**customer managed** policy is your own, like the one above, kept as a separate object with its own
ARN. An **inline** policy is written into one user, group or role and deleted with it.

A **resource-based** policy is attached to the resource itself: an S3 **bucket policy** is the one
you'll meet first (lesson 5.3). It has one extra element, **`Principal`**, which says *who* the rule
is for, because the policy isn't attached to anyone. AWS's docs note that resource-based policies
are always inline.

Other policy types exist (permissions boundaries, session policies, and the organization-wide
policies of lesson 22.1). They can only narrow what identity-based and resource-based policies allow.

## How AWS decides

> **Key idea:** everything is **denied** until something allows it, and an explicit **deny** always wins.

AWS checks every request against all the policies that apply to it. Its rules, from the IAM docs:

1. **By default, every request is denied.** This is an **implicit deny**: nothing said yes.
   (The one exception is the root user, which is why lesson 2.2 locked it away.)
2. **A `Deny` statement that matches wins.** This is an **explicit deny**, and no `Allow`
   anywhere can override it.
3. **Otherwise, a matching `Allow` in an identity-based or resource-based policy allows the
   request.**

Here are two requests from a member of the café's staff:

```sequence
@steps
actor s: Café staff | aws s3 cp @neutral
actor i: IAM | the policy decision @primary
actor b: S3 bucket | cafe-photos-7f3a @blue
s -> i: s3:PutObject menu/latte.jpg
note i: Deny matches? no. Allow matches? yes
i -> b: allowed: store the photo
s -> i: s3:DeleteObject menu/old.jpg
note i: Deny matches: stop here
i -> s: AccessDenied
```

Without the `Deny` statement, the delete would still be refused, because nothing allows it: an
implicit deny. The explicit deny matters on another day. Suppose someone later adds a broad policy such as
`AmazonS3FullAccess` to the staff group. Uploads still work, listings grow, and deletes stay
refused: the `Deny` wins over every `Allow`.

> **You might think:** "If a request is denied, I just need to add an `Allow`."
>
> **Actually:** that only fixes an *implicit* deny. If a `Deny` statement matches, no `Allow` can
> change the result; you have to find and change the deny. Lesson 12.3 shows how to tell the two
> apart from the error message.

## Creating and attaching a policy

> **Key idea:** a customer managed policy is **created once**, then **attached** to groups or roles.

With the CLI (lesson 2.5), creating the policy from the file and attaching it to a group takes two
commands. `111122223333` stands for your account ID:

```bash
aws iam create-policy \
  --policy-name cafe-menu-editor \
  --policy-document file://menu-editor-policy.json \
  --tags Key=Project,Value=cafe
aws iam attach-group-policy \
  --group-name cafe-staff \
  --policy-arn arn:aws:iam::111122223333:policy/cafe-menu-editor
```

When you create or edit a policy in the console, AWS checks its grammar, its ARNs, and its action
and condition key names, and asks you to fix any mistakes. **IAM Access Analyzer** adds further
checks and suggestions. Use the console's policy editor while you learn: it catches typos before
they turn into confusing denials.

This policy works for the CLI. The S3 console also needs to list your buckets before it can show
one; AWS's docs have a longer version of this policy for console users.

## Common mistakes

- **One ARN for bucket and object actions.** `s3:ListBucket` needs the bucket ARN; `s3:GetObject`
  and `s3:PutObject` need `bucket/*` or a folder such as `bucket/menu/*`.
- **`"Action": "*"` and `"Resource": "*"` to make an error go away.** That is administrator
  access. Lesson 12.1 shows how to find the few actions you really need.
- **A made-up `Version`** such as today's date. Use `2012-10-17`.
- **Expecting `Allow` to beat `Deny`.** It never does.
- **Attaching policies to individual users.** Attach them to groups (people) or roles (programs).

## Recap

- A policy is JSON: `Version`, then statements with `Effect`, `Action`, `Resource` and an
  optional `Condition`.
- Actions are `service:Action`; resources are ARNs. Bucket and object ARNs differ.
- AWS managed, customer managed and inline policies attach to identities; resource-based policies
  sit on the resource and name a `Principal`.
- Every request starts as an implicit deny; a matching `Allow` grants it, and an explicit `Deny`
  overrides every `Allow`.

**You now know how to read and write the rules behind every AWS request.** Next, lesson 4.4 gives
programs their permissions without passwords or keys: IAM roles.
