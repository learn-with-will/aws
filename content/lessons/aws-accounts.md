---
slug: aws-accounts
title: "AWS accounts"
topic: aws
kind: task
summary: "Create the café's AWS account: the advanced sign-up, the root user and why it stays locked away, and the free plan versus the paid plan."
goal: "Sign up for an AWS account, explain what an account contains, protect the root user with MFA, and choose between the free plan and the paid plan."
requires: [amazon-web-services]
aliases: [aws-account-and-root-user, aws-free-tier]
tags: [aws-account, root-user, mfa, free-tier, free-plan, sign-up]
related: [administrative-user, aws-pricing, budgets-and-billing-alerts, aws-organizations]
---
## Why you need it

> **Key idea:** an **AWS account** holds your resources and your bill, and its first user can do **everything**.

Before the café can create anything, it needs an AWS account. Two choices during sign-up matter for
months: the kind of sign-up and the plan. And the account comes with one user that can do anything,
including close the account; much of this lesson is about keeping it safe.

## What an account is

> **Key idea:** an account is a **container** for resources and a **security boundary** around them.

AWS's account docs describe two jobs for an account:

- **Resources container.** Everything the café creates belongs to one account and its bill.
- **Security boundary.** Only identities of the account can use its resources; by default, no
  access is allowed between accounts.

Each account has an **account ID**, a 12-digit number such as `123456789012`. You'll see it in the
account's sign-in address (lesson 2.3) and inside the full names of resources, called ARNs (lesson
4.3), such as the user you'll create next:

```text
arn:aws:iam::123456789012:user/cafe-admin
```

The ID isn't a secret. The café starts with one account; lesson 22.1 shows how several accounts work together.

## Two ways to sign up

> **Key idea:** this course uses **Sign up for AWS (advanced)**, the classic account with a root user and full control.

As of December 2026, AWS offers two sign-up paths:

- **Sign up for AWS (new)** uses a login you already have, such as Google or GitHub, and creates a
  preconfigured environment of **projects** in one Region chosen from your contact address. There's
  no root user, and IAM users can't sign in to the console. It's a quick way to try things.
- **Sign up for AWS (advanced)** creates an account where, in AWS's words, you have complete control
  over account configuration and where your content is stored.

This course needs the advanced path: it uses the Region `eu-west-1`, and lesson 2.3 creates an IAM
user who signs in to the console. The new path allows neither.

## The root user

> **Key idea:** the **root user** has complete access; protect it with **MFA**, give it no **access keys**, and use it rarely.

Every new account starts with one identity that has complete access to everything in it: the **root
user**, signed in with the email address and password you sign up with. AWS strongly recommends not
using it for everyday tasks; only a few jobs need it, such as closing the account. AWS's best
practices:

- **Turn on MFA.** **Multi-factor authentication (MFA)** means a second proof after the password, such
  as an authenticator app code or a passkey. AWS requires it for the root user, within 14 days of
  the first sign-in attempt.
- **Don't create access keys**, the long-term credentials for the CLI and SDKs: for root, they would
  give full access to everything, including billing.
- **Use a strong password and an email address the business controls**, such as a shared mailbox.
  That email can reset the root password.

> **You might think:** "The root user is the admin account. I'll use it for everything."
>
> **Actually:** AWS recommends using it only for the tasks that require it. Lesson 2.3 creates an
> administrative IAM user for daily work, so the root user can stay locked away.

## Free plan and paid plan

> **Key idea:** the **free plan** can't cost money but **ends**; the **paid plan** keeps going and bills what the credits don't cover.

New accounts receive USD 100 in credits at sign-up and can earn up to USD 100 more by completing
activities. During sign-up you choose a plan:

| | Free plan | Paid plan |
|---|---|---|
| Charges | None | Beyond the credits |
| Services | A selection | All |
| Ends | After 6 months, or when credits run out | No end |

When the free plan ends, the account **closes**: AWS keeps your content for 90 days, and upgrading
to the paid plan within that time keeps it. The free plan leaves out services that could use up the
credits quickly, such as Savings Plans and Reserved Instances. Joining AWS Organizations or setting
up AWS Control Tower upgrades the account to the paid plan automatically. You can also upgrade any
time with **Upgrade plan** in the console.

Both plans include **Always Free** offers, small monthly allowances on some services. Accounts
created before 15 July 2025 follow the older Free Tier, with 12-month offers, instead. Lessons say
when a step isn't available on the free plan, and lesson 5.2 sets up a budget before anything
costs money.

## Try it

You need an email address the café controls, a phone that can receive calls and SMS, and a payment
card: sign-up can't finish without a valid payment method, even on the free plan.

**Step 1. Sign up.** Open the **Sign up for AWS** page from AWS's advanced sign-up guide. Enter the root user email address and an **AWS account name**
such as `cafe`, then choose **Verify email address**, enter the code from your email, and choose
**Verify**.

**Step 2. Set the root password.** At least 8 characters, mixing character types; keep it in a
password manager.

**Step 3. Choose the plan.** The **free plan** is enough for most of this course.

**Step 4. Contact, billing and phone.** Enter your contact information and accept the AWS Customer
Agreement, add the payment method, and confirm the phone number with the code AWS sends.

**Step 5. Support plan.** Choose **Basic**, which every customer has (lesson 5.1).

**Step 6. Finish.** Choose **Complete sign up**. Activation usually takes a few minutes, but can take
up to 24 hours; an email tells you when it's done.

**Step 7. Add MFA to the root user.** Sign in at the console choosing **Root user**. On the right of
the navigation bar, choose your account name, then **Security credentials**. In the
**Multi-Factor Authentication (MFA)** section, choose **Assign MFA device**, type a **Device name**,
choose **Authenticator app** and **Next**, scan the QR code with an authenticator app, and enter two
codes in a row in **MFA code 1** and **MFA code 2**. Choose **Add MFA**. AWS recommends a passkey or
security key where you can use one.

Stay signed in as root: lesson 2.3 needs it once more.

## Common mistakes

- **Using the new sign-up for this course.** You can't pick `eu-west-1` or create console IAM users.
- **One person's private email for the root user.** If they leave, the café can lose access.
- **Creating root access keys "just for the CLI".** Lesson 2.5 signs the CLI in without any keys.
- **Forgetting the free plan ends.** After six months the account closes unless you upgrade.

## Recap

- An account contains resources and their bill, and is a security boundary; it has a 12-digit ID.
- This course uses Sign up for AWS (advanced); the new sign-up has no root user and fixes the Region.
- The root user can do everything: give it MFA and no access keys, and use it only when you must.
- The free plan charges nothing but ends after six months or when the credits run out; the paid plan
  uses the credits first and bills the rest.

**You now know how to create an AWS account and protect its root user.** Next, lesson 2.3 creates the
everyday administrative user you'll sign in with from now on.
