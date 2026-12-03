---
slug: aws-organizations
title: "AWS Organizations"
topic: governance-and-cost
kind: concept
summary: "One account per environment, grouped in an organization: OUs, SCPs and RCPs as guardrails, one bill, Control Tower and IAM Identity Center."
goal: "Explain why to use several accounts, describe an organization, OUs, SCPs and RCPs, consolidated billing, Control Tower and IAM Identity Center."
requires: [aws-accounts, iam-users-and-groups, iam-policies]
api: ["aws organizations create-organization", "aws organizations create-policy"]
aliases: []
tags: [organizations, scp, rcp, control-tower, identity-center, multi-account]
related: [aws-accounts, iam-users-and-groups, least-privilege, cost-optimization]
---
## Why you need it

> **Key idea:** an **account** is the strongest wall AWS has; production deserves its **own**.

So far the café has one AWS account. Everything lives in it: the experiments from every lesson,
the ordering app and the bill. That's fine for learning, and risky for a business. A clean-up
script meant for a test bucket can delete the production one; a developer who needs full access
to try something gets full access to the orders too; and the bill mixes it all together.

AWS's answer is to use **several accounts**, one per environment or team, and to manage them
together in **AWS Organizations**. Lesson 2.2 called the account the boundary for resources,
bills and access. This lesson uses that boundary on purpose.

## Organizations and accounts

> **Key idea:** one **management account** creates the organization and pays; **member accounts** hold the work.

An **organization** is a group of AWS accounts that you manage centrally:

- The account that creates the organization becomes its **management account**. It invites or
  creates the other accounts, sets policies and pays the bill.
- Every other account is a **member account**. Each stays a full AWS account, with its own
  resources, IAM and root user.
- Accounts are arranged in a tree. At the top is the **root**; below it you create
  **organizational units** (OUs), folders for accounts that need the same rules.

AWS's best practices for the management account are short: use it only for tasks that *require*
the management account, and don't deploy workloads to it. The café's tree could look like this:

```flow
root: Root | the organization @neutral
mgmt: Management account | billing, policies @primary
wl: Workloads OU | guardrails @blue
dev: cafe-dev | experiments @green
prod: cafe-prod | the ordering app @green
root -> mgmt
root -> wl
wl -> dev
wl -> prod
```

A policy attached to the Workloads OU applies to both accounts under it.

## Guardrails: SCPs and RCPs

> **Key idea:** **SCPs** and **RCPs** set the **maximum** permissions in member accounts; they never **grant** any.

Organizations adds two policy types that IAM alone doesn't have. Both need an organization with
**all features** enabled, rather than consolidated billing only.

- A **service control policy** (SCP) limits what the IAM users and roles in member accounts can
  do. AWS describes it as the maximum available permissions: if an SCP doesn't allow an action,
  no identity policy in that account can.
- A **resource control policy** (RCP) limits what can be done to the *resources* in member
  accounts, for example by principals from outside your organization. It works only for the
  services AWS lists, such as S3, STS, KMS, SQS and Secrets Manager.

AWS recommends one SCP for every organization, attached at the root: deny member accounts leaving
the organization or closing themselves without the management account's approval.

```json
// deny-leave-and-close.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Deny",
      "Action": ["organizations:LeaveOrganization", "account:CloseAccount"],
      "Resource": "*"
    }
  ]
}
```

The syntax is the policy language from lesson 4.3. Lesson 12.1 placed SCPs in the evaluation
order: a request needs an Allow from IAM *and* must not be blocked by an SCP or RCP.

> **You might think:** "An SCP that allows S3 gives my developers access to S3."
>
> **Actually:** SCPs and RCPs never grant anything. The developers still need an IAM policy that
> allows S3; the SCP only decides whether that Allow can take effect. And neither applies to the
> management account, another reason to keep work out of it.

## One bill

> **Key idea:** **consolidated billing** sends one bill to the management account and adds usage together.

Every organization has **consolidated billing**, at no extra cost. The management account pays
for all member accounts and sees each account's charges. Usage is combined across the accounts, so
volume pricing, Reserved Instances and Savings Plans (lesson 22.2) are shared. Cost Explorer can
then show the café's costs per account: development and production apart at last.

## Control Tower and IAM Identity Center

> **Key idea:** **Control Tower** sets up a governed **landing zone**; **IAM Identity Center** signs people in to every account.

Building the structure by hand takes many steps. **AWS Control Tower** does it for you: it sets up
a **landing zone**, a multi-account environment based on AWS's best practices, using Organizations,
IAM Identity Center and other services. It adds:

- **Controls** (also called guardrails), in three kinds: **preventive** ones stop an action,
  **detective** ones report resources that break a rule, and **proactive** ones check resources
  before CloudFormation creates them.
- **Account Factory**, a template for creating new accounts that already follow the rules.

With many accounts, IAM users per account (lesson 4.2) stop scaling. **IAM Identity Center** is
AWS's recommended way to sign people in: one sign-in, then a choice of accounts and roles.
**Permission sets**, such as "administrator" or "view only", are defined once and assigned to
people in each account. AWS calls the **organization instance** of Identity Center the best
practice; it's the only kind that can manage access to AWS accounts.

## The free plan catch

> **Key idea:** creating an organization or a landing zone moves a **free-plan** account to the **paid plan**.

AWS's billing documentation lists what upgrades a free-plan account: joining AWS Organizations and
setting up a Control Tower landing zone are both on the list. The IAM Identity Center guide adds
that the free-tier credits **expire immediately** when you create an organization.

That's why this course used IAM users and no organization: learners keep their credits. When
the café goes into production for real, with a paid account, the setup above is the one to build.
Creating the organization is one command, run in the future management account:

```bash
aws organizations create-organization --feature-set ALL
```

Don't run it on a free-plan account you want to keep free.

## Common mistakes

- **Workloads in the management account.** SCPs don't protect it; keep it for billing and policies.
- **Expecting an SCP to grant access.** It only limits; IAM policies still allow.
- **One account for everything.** Separate production from experiments with an account boundary.
- **IAM users in every account.** Use IAM Identity Center and permission sets instead.
- **Creating an organization on the free plan by accident.** The credits expire at once.

## Recap

- Separate accounts keep production apart from experiments, with separate access and costs.
- An organization has one management account, member accounts and OUs under a root.
- SCPs limit identities and RCPs limit access to resources in member accounts; neither grants.
- Consolidated billing gives one bill and shares discounts across accounts.
- Control Tower builds a governed landing zone; IAM Identity Center signs people in to all
  accounts. Both move a free-plan account to the paid plan.

**You now know how a business runs many AWS accounts as one.** Next, lesson 22.2 keeps the bill
under control: cost optimization.
