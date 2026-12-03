---
slug: iam-users-and-groups
title: "IAM users and groups"
topic: identity-and-access
kind: task
summary: "Give each person their own sign-in and their permissions through a group: a view-only group for the café's manager, with no access keys."
goal: "Explain principals, authentication and authorization, create an IAM group and user with the CLI, give view-only access, and place IAM Identity Center."
requires: [shared-responsibility-model, administrative-user, aws-cli]
api: ["aws iam create-group", "aws iam create-user", "aws iam add-user-to-group"]
aliases: [iam-identities]
tags: [iam, users, groups, authentication, authorization]
related: [administrative-user, iam-policies, iam-roles, aws-organizations]
---
## Why you need it

> **Key idea:** **one person, one sign-in**, and permissions that come from what the person **does**.

The café's manager wants to see what's running on AWS: which instances exist, which buckets, which
alarms. They shouldn't be able to change anything, and they shouldn't share your sign-in. In lesson
2.3 you created an administrative user for yourself. This lesson explains what you built there and
adds a second person the right way.

**IAM** (AWS Identity and Access Management) is the service that controls who can sign in to your
account and what they can do once they're in.

## Principals, authentication and authorization

> **Key idea:** AWS first checks **who** you are (**authentication**), then **what** you may do (**authorization**).

Every request to AWS comes from a **principal**: the person or application behind it, acting
through an IAM user, an IAM role (lesson 4.4) or another identity AWS trusts. IAM handles each
request in two steps:

1. **Authentication**: IAM matches the sign-in credentials (a password, or the temporary
   credentials from `aws login`) to a principal. If they don't match, the request stops here.
2. **Authorization**: IAM checks the principal's policies to decide whether this action on this
   resource is allowed. Lesson 4.3 shows how that decision works.

Clicking a service in the console is already a request: opening the EC2 console asks IAM whether
you may list your instances.

## IAM users

> **Key idea:** an IAM **user** is one identity with **long-term** credentials: a password for the console, and optionally access keys.

An **IAM user** belongs to one AWS account and has a name, such as `cafe-manager`, and its own
credentials:

- a **console password**, so the person can sign in to the AWS Management Console;
- **MFA** (multi-factor authentication): a second proof, such as a code from an app on their phone;
- optionally, **access keys** for programs. People don't need them: the console needs a password,
  and the CLI can use `aws login` (lesson 2.5).

User names appear in ARNs, so AWS advises against putting personal information into them; a role
name like `cafe-manager` is enough. Each user starts with **no permissions** at all.

> **You might think:** "IAM users are how everyone should sign in to AWS."
>
> **Actually:** AWS's best practices recommend that people sign in through an identity provider
> with temporary credentials, which is what **IAM Identity Center** does. It needs an organization
> in AWS Organizations, and on the free plan creating one moves the account to the paid plan. So
> this course uses IAM users for its few people, with MFA and no access keys, and lesson 22.1
> moves to IAM Identity Center.

## IAM groups

> **Key idea:** attach policies to a **group**, then add users to it: their permissions follow their **job**.

An **IAM user group** is a collection of IAM users. Policies attached to the group apply to every
user in it. AWS's docs list a few rules:

- A group can contain many users, and a user can belong to several groups.
- Groups can't contain other groups.
- There is no built-in "everyone" group.
- A group isn't a principal: it gives permissions, but nobody signs in *as* a group.

For the café, two groups cover everyone for now: `admins` from lesson 2.3, with
`AdministratorAccess`, and `cafe-managers`, with the AWS managed policy **`ViewOnlyAccess`**.
AWS describes it as letting a user see a list of resources and their basic details in the account
across services, without reading what's inside them. That's exactly the manager's job. Its
bigger sibling `ReadOnlyAccess` also includes actions such as `s3:Get*`, which read the files in
buckets, and a manager doesn't need that.

When someone changes jobs, you move them to another group. When they leave, you delete their user.
Nobody's permissions are copied by hand.

## Try it

You need the AWS CLI signed in as your administrative user (lesson 2.5). Nothing here costs money:
IAM has no charge.

**Step 1. A group with view-only access.**

```bash
aws iam create-group --group-name cafe-managers
aws iam attach-group-policy \
  --group-name cafe-managers \
  --policy-arn arn:aws:iam::aws:policy/job-function/ViewOnlyAccess
aws iam attach-group-policy \
  --group-name cafe-managers \
  --policy-arn arn:aws:iam::aws:policy/IAMUserChangePassword
```

The second policy, `IAMUserChangePassword`, lets members change their own password, which they
must do at first sign-in (step 3).

**Step 2. The manager's user, in the group.**

```bash
aws iam create-user \
  --user-name cafe-manager \
  --tags Key=Project,Value=cafe
aws iam add-user-to-group \
  --group-name cafe-managers \
  --user-name cafe-manager
```

**Step 3. A console password.** `read -s` asks for the password without showing it or saving it
in your shell history:

```bash
read -s -p "Temporary password: " PW; echo
aws iam create-login-profile \
  --user-name cafe-manager \
  --password "$PW" \
  --password-reset-required
unset PW
```

Give the manager the password and your account's sign-in URL from lesson 2.3. At first sign-in
they must choose a new password.

**Step 4. MFA.** An administrator can assign a virtual MFA device to another user in the IAM
console: open the user, choose the **Security credentials** tab, then **Assign MFA device**. AWS
notes that you need the phone that will hold the device to finish, so do it together with the
manager. Letting users manage their own MFA device needs one more policy, which AWS's IAM docs
give as an example.

**Step 5. Check.**

```bash
aws iam list-groups-for-user --user-name cafe-manager --output table
aws iam list-attached-group-policies --group-name cafe-managers --output table
```

The first lists `cafe-managers`; the second lists `ViewOnlyAccess` and `IAMUserChangePassword`.
Signed in as `cafe-manager`, the manager can open the EC2 console and see the list of instances,
but launching one fails: nothing in their policies allows it.

Keep the group and the user: the manager will use them. To remove the user later, the simplest way is
the IAM console: select the user under **Users** and choose **Delete**. With the CLI, IAM's docs
list what has to go first (the password, the MFA device, group memberships and more).

## Common mistakes

- **Sharing one sign-in.** Each person gets their own user, so CloudTrail (lesson 17.5) can tell
  who did what.
- **Attaching policies to users.** Attach them to groups; it's easier to see and change.
- **Access keys for people.** Use the console password and `aws login` instead.
- **No MFA.** AWS recommends MFA for every IAM user.
- **`ReadOnlyAccess` where `ViewOnlyAccess` is enough.** Reading data is more than seeing what
  exists.

## Recap

- Requests come from principals; IAM authenticates them, then authorizes each action.
- An IAM user has long-term credentials: a console password, MFA, and access keys only if a program
  needs them.
- Groups collect users and carry their policies; groups don't nest and aren't principals.
- `ViewOnlyAccess` shows what exists without reading its contents.
- AWS recommends federation with IAM Identity Center for people; this course starts with IAM users
  and moves in lesson 22.1.

**You now know how to give each of the café's people their own sign-in and the right group.** Next,
lesson 4.3 looks inside the policies that groups carry.
