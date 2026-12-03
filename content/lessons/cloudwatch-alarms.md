---
slug: cloudwatch-alarms
title: "CloudWatch alarms"
topic: monitoring
kind: task
summary: "Let CloudWatch watch for you: alarm states, periods and datapoints, missing data, thresholds customers would notice, e-mail through SNS, and composite alarms."
goal: "Create metric alarms with sensible periods and missing-data handling, notify an SNS topic by e-mail, test an alarm, and combine alarms into a composite alarm."
requires: [cloudwatch-metrics]
api: ["aws cloudwatch put-metric-alarm", "aws cloudwatch set-alarm-state", "aws sns subscribe"]
aliases: [cloudwatch-alarms-and-notifications]
tags: [cloudwatch, alarms, sns, notifications, composite-alarms, monitoring]
related: [cloudwatch-metrics, cloudwatch-logs, amazon-sns, auto-scaling-groups]
---
## Why you need it

> **Key idea:** nobody watches a dashboard all day; an **alarm** watches a metric and **acts** when it crosses a line.

The café's dashboard from lesson 17.1 is useful only while someone looks at it. If the API starts
failing at 21:00, the owner should hear about it then, not when customers complain the next
morning. A **CloudWatch alarm** compares a metric with a threshold, minute after minute, and does
something when the result changes: sends a message, scales a group, or opens an incident.

## Alarm states

> **Key idea:** an alarm is **OK**, **ALARM** or **INSUFFICIENT_DATA**, and acts when its state **changes**.

A **metric alarm** watches one metric, or a math expression over several, and is always in one of
three states:

- `OK`: the metric is within the threshold.
- `ALARM`: the metric is outside it.
- `INSUFFICIENT_DATA`: the alarm has just started, the metric doesn't exist, or there isn't enough
  data to decide.

Each state can have **actions**. For a metric alarm, an action can notify an **Amazon SNS topic**,
perform an EC2 action (such as reboot) or an Auto Scaling action, or open an incident or an
investigation. Actions run on a change of state that lasts, not over and over while the state
stays the same. The target tracking policy in lesson 7.3 worked this way: Auto Scaling created
alarms whose actions changed the group's size.

CloudWatch now has two newer kinds too: **PromQL alarms** on OpenTelemetry metrics, and **log
alarms** that run a Logs Insights query on a schedule. This lesson uses metric alarms.

## Periods and datapoints

> **Key idea:** an alarm looks at **N** recent periods and goes to ALARM when **M** of them breach: "**M out of N**".

Three settings decide when an alarm fires:

- **Period**: the length of each data point, such as 60 seconds. Use at least the metric's own
  resolution: EC2 basic monitoring sends every 5 minutes, so a 1-minute period on it sees gaps.
- **Evaluation periods** (N): how many recent periods to look at.
- **Datapoints to alarm** (M): how many of those must breach.

With a period of 60, N = 5 and M = 3, one bad minute doesn't wake anyone, but three bad minutes
out of five do. That's the main tool against noise.

**Missing data** needs a decision too. If no requests reach the ALB, `HTTPCode_Target_5XX_Count`
reports nothing at all. By default (`missing`), an alarm with no data in its whole window goes to
`INSUFFICIENT_DATA`. For an error count, no data means no errors, so set
`--treat-missing-data notBreaching`. The other choices are `breaching` and `ignore` (keep the
current state).

## Thresholds that matter

> **Key idea:** alarm on what **customers feel**, errors and slowness, not on every busy CPU.

An alarm that fires every lunchtime because CPU hits 80% teaches people to ignore alarms: that's
**alert fatigue**. Auto Scaling already handles busy CPUs. Good alarms for the café:

- **`cafe-alb-5xx`**: `HTTPCode_Target_5XX_Count` (errors from the API) summed per minute, above a
  few in 3 out of 5 minutes. `HTTPCode_ELB_5XX_Count` covers errors from the ALB itself, such as
  the 502s and 503s of lesson 7.4.
- **Slow responses**: the p95 of `TargetResponseTime` above, say, one second.
- **No healthy targets**: AWS's ALB docs suggest alarming on the **Minimum** of
  `UnHealthyHostCount` when it's non-zero for more than one data point.
- **Business signals**: failed orders, or `OrdersPlaced` at zero during opening hours.

This is the café's ALB alarm, for when the app from lesson 13.3 runs; `$TOPIC` is the SNS topic
from the Try it below. The `LoadBalancer` dimension is the end of the ALB's ARN, from `app/` on:

```bash
ALB_DIM=$(aws elbv2 describe-load-balancers --names cafe-alb \
  --query 'LoadBalancers[0].LoadBalancerArn' --output text | cut -d/ -f2-)
aws cloudwatch put-metric-alarm --alarm-name cafe-alb-5xx \
  --namespace AWS/ApplicationELB --metric-name HTTPCode_Target_5XX_Count \
  --dimensions Name=LoadBalancer,Value="$ALB_DIM" \
  --statistic Sum --period 60 --evaluation-periods 5 --datapoints-to-alarm 3 \
  --threshold 5 --comparison-operator GreaterThanThreshold \
  --treat-missing-data notBreaching --alarm-actions "$TOPIC"
```

## Notifications

> **Key idea:** alarms tell **people** through an **SNS topic**; each person **subscribes** and confirms.

**Amazon SNS** (Simple Notification Service, lesson 16.3) delivers a message published to a
**topic** to every **subscription**: e-mail addresses, text messages, queues or functions. The café
has one topic, `cafe-alerts`, and the owner subscribes by e-mail. SNS sends a confirmation link
first; until the owner clicks it, the subscription stays `PendingConfirmation` and gets nothing.

## Composite alarms

> **Key idea:** a **composite alarm** combines other alarms with **AND**, **OR** and **NOT**, so one incident sends **one** message.

When the database slows down, the API returns errors *and* responses get slow: two alarms, two
e-mails, one problem. A **composite alarm** has a rule over other alarms' states, such as:

```text
ALARM("cafe-alb-5xx") OR ALARM("cafe-latency")
```

Give the actions to the composite alarm and leave the child alarms without actions. Composite
alarms evaluate only states, never metrics, and can notify SNS but can't take EC2 or Auto Scaling
actions.

## Try it

You need the AWS CLI signed in as your administrative user and an e-mail address you can read.
No app has to run: you send the failures yourself.

**Step 1. The topic and your subscription.** Then click the link in the e-mail from AWS:

```bash
export AWS_REGION=eu-west-1
TOPIC=$(aws sns create-topic --name cafe-alerts \
  --tags Key=Project,Value=cafe --query TopicArn --output text)
aws sns subscribe --topic-arn "$TOPIC" --protocol email \
  --notification-endpoint you@example.com
```

**Step 2. An alarm on failed orders.** At least 3 failures in a minute, missing data counts as fine:

```bash
aws cloudwatch put-metric-alarm --alarm-name cafe-orders-failed \
  --namespace Cafe --metric-name OrdersFailed \
  --statistic Sum --period 60 --evaluation-periods 1 \
  --threshold 3 --comparison-operator GreaterThanOrEqualToThreshold \
  --treat-missing-data notBreaching \
  --alarm-actions "$TOPIC" --ok-actions "$TOPIC"
```

**Step 3. Test the notification** without waiting for a real failure. The CLI docs say the alarm
returns to its real state quickly, often within seconds, so a second e-mail may follow from the OK
action:

```bash
aws cloudwatch set-alarm-state --alarm-name cafe-orders-failed \
  --state-value ALARM --state-reason "Testing the e-mail"
```

**Step 4. A real breach.** Send five failures, then check the state after a minute or two:

```bash
aws cloudwatch put-metric-data --namespace Cafe \
  --metric-name OrdersFailed --unit Count --value 5
aws cloudwatch describe-alarms --alarm-names cafe-orders-failed \
  --query 'MetricAlarms[0].[StateValue,StateReason]' --output text
```

It shows `ALARM`, an e-mail arrives, and a minute later the alarm returns to `OK` with a second
e-mail.

**Step 5. Clean up.**

```bash
aws cloudwatch delete-alarms --alarm-names cafe-orders-failed
aws sns delete-topic --topic-arn "$TOPIC"
```

## Common mistakes

- **Alarming on CPU spikes.** Alarm on errors and slowness; let Auto Scaling handle CPU.
- **M = N = 1 on a noisy metric.** Use "M out of N" so one bad minute doesn't page anyone.
- **Missing data left at the default for error counts.** No requests means no errors:
  `notBreaching`.
- **An unconfirmed subscription.** The alarm fires and nobody hears it.
- **A period shorter than the metric's resolution.** The alarm sees gaps.

## Recap

- A metric alarm is OK, ALARM or INSUFFICIENT_DATA, and acts on lasting state changes.
- Period, evaluation periods and datapoints to alarm make "M out of N"; choose how missing data
  counts.
- Alarm on what customers feel: 5xx counts, p95 response time, unhealthy targets, failed orders.
- SNS topics deliver alarm messages to confirmed subscribers.
- Composite alarms combine alarms, so one problem sends one message.

**You now know how to make CloudWatch tell the café when something's wrong.** Next, lesson 17.4
follows a single order through every part of the app: tracing.
