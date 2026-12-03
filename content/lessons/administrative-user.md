---
slug: administrative-user
title: "Administrative user"
topic: aws
kind: task
summary: "Stop using root: an IAM user with a console password, MFA and administrator rights through a group, signed in at your account's own sign-in URL."
goal: "Create an administrative IAM user in an admins group, give IAM users access to billing, sign in at the account's sign-in URL, and add MFA."
requires: [aws-accounts]
aliases: []
tags: [iam, iam-user, administrator, mfa, sign-in, root-user]
related: [aws-accounts, iam-users-and-groups, iam-policies, aws-cli]
---
## Why you need it

> **Key idea:** do daily work as an **administrative user**, so the root user can stay locked away.

Lesson 2.2 left the café with one identity: the root user. It can do anything, including close the
account, and AWS recommends using it only for the few tasks that need it. Yet someone has to create
servers, buckets and budgets every day.

This lesson creates that someone: a user for yourself that has administrator rights but isn't root.
It only gives the steps; chapter 4 explains users, groups and policies properly.

## IAM users

> **Key idea:** **IAM** manages who can sign in to your account and what they may do; an **IAM user** is one identity in it.

**AWS Identity and Access Management (IAM)** is the service that controls access to an AWS account.
An **IAM user** is an identity inside your account with its own name and credentials. For a person,
the credential is a **console password**, ideally with MFA. The user has no permissions until you
give it some.

The café's administrator gets:

- an IAM user, `cafe-admin`, with a console password;
- membership of a **group**, `admins`, that has the AWS managed policy **AdministratorAccess**, which
  allows every action on every resource;
- MFA, as for the root user.

Giving permissions to a group instead of the user directly is AWS's recommendation: the next
administrator just joins the group. Lesson 4.2 explains groups and lesson 4.3 the policies.

An administrator can do almost everything root can, so why bother? Because root keeps the few
account-level powers (closing the account, changing its settings), and because an IAM user can be
limited by policies, given its own MFA and deleted when it's no longer needed. The root user stays
for the life of the account, with full access to everything in it.

## Why not IAM Identity Center yet

> **Key idea:** AWS prefers **IAM Identity Center** for people, but it needs an **organization**, and that ends the free plan.

AWS's docs recommend **IAM Identity Center** for people's access: a central place for users who sign
in to one or many accounts with temporary credentials. It's the right choice for a business with
several accounts.

Its recommended setup is an organization instance, and that requires **AWS Organizations**. On a
free-plan account, creating an organization upgrades the account to the paid plan, and the free
credits expire immediately, as the Identity Center docs warn. So this course starts with an IAM
user, which works on the free plan, and moves to Identity Center with Organizations in lesson 22.1.

These steps apply to accounts created with **Sign up for AWS (advanced)**. With the new sign-up,
you can't create IAM users with console access at all (lesson 2.2).

## Try it

Signed in as the root user. Everything here is free.

**Step 1. Let IAM users see billing.** By default, IAM users can't open the Billing and Cost
Management console, even with permissions; the root user must switch this on first. On the right of
the navigation bar, choose your account name, then **Account**. Find **IAM User and Role Access to
Billing Information**, choose **Edit**, select **Activate IAM Access**, and choose **Update**.
Without this, the budget in lesson 5.2 won't open.

**Step 2. Open IAM.** Type `IAM` in the console's search box and open **IAM**. IAM is global: it
doesn't depend on the Region selected in the navigation bar.

**Step 3. Create the user and the group.** In the navigation pane, choose **Users**, then
**Create user**.

- On **Specify user details**, enter the **User name** `cafe-admin`. Choose to give the user access
  to the AWS Management Console, and set a custom password (or let IAM generate one and note it).
  Choose **Next**.
- On **Set permissions**, choose **Add user to group**, then **Create group**. For **User group
  name**, enter `admins`; under **Permissions policies**, select **AdministratorAccess**; choose
  **Create user group**.
- Select the new `admins` group and choose **Next**. Check the summary and choose **Create user**.

**Step 4. Note the sign-in URL.** IAM users don't sign in on the root user's page. Each account has
its own sign-in URL with the account ID in it:

```text
https://123456789012.signin.aws.amazon.com/console
```

Optionally, give the account an **alias** to replace the number: in IAM, choose **Dashboard**, and
in the **AWS Account** section, next to **Account Alias**, choose **Create**. An alias may only
contain digits, lowercase letters and hyphens, must be unique, and appears publicly in the URL, so
use something like `corner-cafe`, not anything secret. The URL with the ID keeps working. Bookmark
the URL by typing it, as AWS suggests, rather than saving a redirected page.

**Step 5. Sign in as `cafe-admin`.** Sign out of root, open the sign-in URL, and enter the user name
and password.

**Step 6. Add MFA.** In IAM, choose **Users**, then `cafe-admin`, then the **Security credentials**
tab. Under **Multi-factor authentication (MFA)**, choose **Assign MFA device**, type a **Device
name**, choose **Authenticator app** and **Next**. Scan the QR code, enter two codes in a row in
**MFA code 1** and **MFA code 2**, and choose **Add MFA**. AWS recommends a passkey or security key
where possible.

From now on, sign in as `cafe-admin`. Keep the root user's details somewhere safe for the rare tasks
that need them.

## Common mistakes

- **Attaching AdministratorAccess to the user directly.** Use the group, so permissions live in one
  place.
- **Skipping MFA on the administrator.** It holds almost as much power as root.
- **Forgetting to activate IAM access to billing.** The admin then can't open the billing pages,
  even with AdministratorAccess.
- **Putting something private in the account alias.** It's part of a public URL.
- **Going back to root out of habit.** Only the root-only tasks need it.

## Recap

- IAM controls access to the account; an IAM user is one identity with its own credentials.
- `cafe-admin` gets a console password, MFA, and AdministratorAccess through the `admins` group.
- The root user must activate IAM access to billing before IAM users can use the billing console.
- IAM users sign in at the account's sign-in URL, with the account ID or an alias in it.
- IAM Identity Center needs AWS Organizations, which ends the free plan; it comes in lesson 22.1.

**You now know how to set up a safe everyday sign-in for the café's AWS account.** Next, lesson 2.4
tours the console you'll use with it, and AWS CloudShell inside it.
