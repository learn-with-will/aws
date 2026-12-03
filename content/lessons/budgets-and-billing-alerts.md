---
slug: budgets-and-billing-alerts
title: "Budgets and billing alerts"
topic: costs
kind: task
summary: "Watch the bill before it surprises you: free tier alerts, a monthly cost budget with email alerts, Cost Explorer by service and tag, and budget actions."
goal: "Open billing to IAM users, create a monthly cost budget with email alerts, use Cost Explorer and cost allocation tags, and say what budgets don't do."
requires: [aws-pricing, administrative-user, aws-cli]
api: ["aws budgets create-budget", "aws ce get-cost-and-usage"]
aliases: [aws-budgets-and-billing-alarms, aws-cost-tools]
tags: [budgets, billing, cost-explorer, tags, alerts]
related: [aws-pricing, project-menu-page, ec2-costs, cost-optimization]
---
## Why you need it

> **Key idea:** a **budget** watches your costs and **emails** you before they get out of hand.

The café's owner has one worry left about the cloud: a server left running over a holiday, found
only when the bill arrives. Lesson 5.1 showed that every hour of every resource is paid for, by
credits or by card. From the next chapter on, the course creates resources that cost money, so this
lesson sets up the safety net first.

**AWS Budgets** tracks your costs and usage against amounts you set and sends alerts. **AWS Cost
Explorer** shows what you've spent, by service, day or tag. Both live in the **Billing and Cost
Management** console.

## Billing access for IAM users

> **Key idea:** IAM users can't see billing until the **root user** activates **IAM access**.

By default, IAM users and roles can't open the Billing and Cost Management console, even with
policies that allow it. Your administrative user from lesson 2.3 needs this switched on once, by
the root user:

1. Sign in as the root user (lesson 2.2).
2. On the navigation bar, choose your account name, then **Account**.
3. Find **IAM User and Role Access to Billing Information** and choose **Edit**.
4. Select **Activate IAM Access** and choose **Update**.

Then sign out and go back to your administrative user. Its `AdministratorAccess` policy now covers
billing too. The setting controls the console pages only; the Budgets and Cost Explorer APIs that
the CLI uses work without it.

## Free tier usage alerts

> **Key idea:** AWS **emails** you at **85 percent** of a free tier limit, with nothing to set up.

AWS sends **free tier usage alerts** automatically to accounts that aren't an organization's
management account. When you pass 85 percent of a service's free tier limit, an email goes to the
root user's address. You can change that address under **Billing preferences**, **Alert
preferences**. On the free plan you also get emails about your credit balance and when the plan is
about to end.

These alerts only cover free tier limits. For "tell me when the café costs more than I planned",
you need a budget.

## Cost budgets

> **Key idea:** a **cost budget** compares spending with an amount, for **actual** and **forecasted** costs.

A budget has an amount, a period (usually monthly) and **notifications**: "email me when actual
costs pass 80 percent" or "when the forecast for this month passes 100 percent". The console's
**Use a template (simplified)** option offers a **Zero spend budget**, which alerts you once
spending goes past the free tier, and a **Monthly cost budget**.

One setting matters for credits. By default a budget **includes credits**: the AWS credits
applied to your account count in the budget and offset the costs they pay for, so the budget may
show very little. Setting `IncludeCredit` to `false` leaves credits out, so the budget watches what
your usage costs before credits and warns you while they're being used up.

> **You might think:** "With a budget in place, AWS stops me from spending more."
>
> **Actually:** a budget **warns**; it doesn't stop anything. AWS's docs also warn that alerts come
> after a delay: budget data is updated up to three times a day, so costs can pass the threshold
> before the email arrives. Turning things off is still your job.

**Budget actions** can do more: when a threshold is reached, automatically or after your approval,
AWS Budgets can apply an IAM policy that denies creating resources, apply a service control policy
(lesson 22.1), or stop chosen EC2 or RDS instances. They need a role for AWS Budgets to use, so
this course leaves them for later.

AWS's newer sign-up experience has a separate feature, the **spend limit**, which pauses a
project when its costs reach the limit. It isn't available to accounts created with the
**Sign up for AWS (advanced)** path that this course uses, so here budgets are the tool.

## Try it

You need the AWS CLI signed in as your administrative user (lesson 2.5). AWS's pricing page for Budgets
says monitoring budgets and receiving their notifications is free.

**Step 1. The budget file.** Choose your own amount; `10` USD is the example:

```json
// cafe-budget.json
{
  "BudgetName": "cafe-monthly",
  "BudgetType": "COST",
  "TimeUnit": "MONTHLY",
  "BudgetLimit": { "Amount": "10", "Unit": "USD" },
  "CostTypes": { "IncludeCredit": false }
}
```

Without a start date, the budget starts at the beginning of the current month.

**Step 2. The alerts file.** Two notifications, both sent to your email address:

```json
// cafe-alerts.json
[
  {
    "Notification": { "NotificationType": "ACTUAL", "ComparisonOperator": "GREATER_THAN",
                      "Threshold": 80, "ThresholdType": "PERCENTAGE" },
    "Subscribers": [{ "SubscriptionType": "EMAIL", "Address": "owner@example.com" }]
  },
  {
    "Notification": { "NotificationType": "FORECASTED", "ComparisonOperator": "GREATER_THAN",
                      "Threshold": 100, "ThresholdType": "PERCENTAGE" },
    "Subscribers": [{ "SubscriptionType": "EMAIL", "Address": "owner@example.com" }]
  }
]
```

**Step 3. Create the budget.** It needs your 12-digit account ID; the first line asks AWS
for it:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
aws budgets create-budget \
  --account-id "$ACCOUNT" \
  --budget file://cafe-budget.json \
  --notifications-with-subscribers file://cafe-alerts.json
```

The command prints nothing when it succeeds. Open **Budgets** in the console to see
`cafe-monthly`.

**Step 4. Activate the `Project` tag for cost reports.** Lessons tag every resource with
`Project=cafe`. A tag only shows up in Cost Explorer after you **activate** its key as a **cost
allocation tag**:

```bash
aws ce update-cost-allocation-tags-status \
  --cost-allocation-tags-status TagKey=Project,Status=Active
```

A tag key appears for activation only after you've applied it to a resource, and AWS's docs say
that can take up to 24 hours, plus up to 24 more hours to activate. So run this step again a day
after lesson 5.3 creates the first tagged resource.

**Step 5. Look at costs in Cost Explorer.** Open **Cost Explorer** in the console once to turn it
on; AWS then prepares your data, and the current month appears after about 24 hours. Group the
chart by **Service**, then by **Tag: Project**. The console is free to use; each Cost Explorer
**API** request is charged, so the CLI version is for when you need it in a script:

```bash
aws ce get-cost-and-usage \
  --time-period Start=2026-12-01,End=2027-01-01 \
  --granularity MONTHLY \
  --metrics UnblendedCost \
  --group-by Type=DIMENSION,Key=SERVICE
```

Keep the budget: it watches the rest of the course.

## Common mistakes

- **Trusting a budget to stop spending.** It sends emails; you delete resources.
- **Leaving `IncludeCredit` at its default on a credits account.** The budget then sees little or
  nothing until the credits run out.
- **Expecting instant alerts.** Budget data updates up to three times a day.
- **Forgetting to activate IAM access to billing.** Your administrative user then can't open the
  billing pages.
- **Tags that never appear in Cost Explorer.** Activate the key as a cost allocation tag.

## Recap

- The root user activates IAM access to billing once; then IAM users with permission can use it.
- Free tier usage alerts arrive automatically at 85 percent of a limit.
- A cost budget emails you on actual or forecasted costs; with `IncludeCredit` set to `false`, it
  also watches usage that credits pay for.
- Budgets warn after a delay and never stop spending; budget actions can apply policies or stop
  instances.
- Cost Explorer shows costs by service and by activated cost allocation tags.

**You now know how to keep an eye on the bill.** Next, lesson 5.3 puts the café's menu page on AWS
and watches what it costs.
