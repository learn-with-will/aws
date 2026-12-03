---
slug: lambda-triggers
title: "Lambda triggers"
topic: aws-lambda
kind: task
summary: "How events reach a function: synchronous, asynchronous and polled invocations, a nightly EventBridge Scheduler schedule, and who may invoke a function."
goal: "Tell the three invocation types apart, schedule the nightly report with EventBridge Scheduler and its role, and explain a function's resource-based policy."
requires: [lambda-functions, iam-policies]
api: ["aws scheduler create-schedule", "aws lambda add-permission"]
aliases: [lambda-triggers-and-invocations]
tags: [lambda, triggers, eventbridge-scheduler, invocation, permissions]
related: [lambda-functions, amazon-eventbridge, amazon-sqs, lambda-web-functions]
---
## Why you need it

> **Key idea:** a function does nothing until something **invokes** it.

The café's report function from lesson 8.2 works, but only when you run `aws lambda invoke`
yourself. The owner wants it every night at 23:00, after closing, without anyone remembering.
Lambda functions run when a **trigger** sends them an event, and how that event arrives decides
who waits, who retries and who needs permission.

## Three ways to invoke

> **Key idea:** **synchronous** callers wait, **asynchronous** events are queued, and **event source mappings** poll.

Lambda's documentation sorts invocations into three kinds:

| Kind | How it works | Examples |
|---|---|---|
| Synchronous | The caller waits for the result | `aws lambda invoke`, function URLs, API Gateway |
| Asynchronous | Lambda queues the event and answers at once | S3 events, SNS, EventBridge, EventBridge Scheduler |
| Event source mapping | Lambda reads batches from a queue or stream | SQS, Kinesis, DynamoDB Streams, Kafka |

The difference matters when something goes wrong:

- **Synchronous:** the error goes back to the caller, which decides whether to try again.
- **Asynchronous:** Lambda retries for you. If the function returns an error, Lambda by default runs
  it **two more times**, waiting a minute before the second attempt and two before the third. Events
  that fail every attempt can go to a dead-letter queue or a failure destination.
- **Event source mapping:** Lambda polls the queue or stream itself and invokes the function with
  a **batch** of records. Lesson 16.2 does this with an SQS queue.

Because asynchronous events can be retried, the same event can reach your function more than once.
A report that's written twice does no harm; a payment taken twice does. Code for asynchronous
triggers should cope with repeats.

## Who may invoke a function

> **Key idea:** a service invokes your function through the function's **resource-based policy** or through a **role** you give it.

Calling a function is an IAM action, `lambda:InvokeFunction`. Your administrative user has it. An
AWS service has it only if you grant it, in one of two ways:

- **The function's resource-based policy** (lesson 4.3). Most services, such as S3 and SNS, need a
  statement on the function that names the service as `Principal`. `aws lambda add-permission`
  adds one. For S3 events from the café's photo bucket it would look like this (the console adds
  it for you when you create the trigger there):

```bash
aws lambda add-permission \
  --function-name cafe-photo-resizer \
  --statement-id s3-invoke \
  --action lambda:InvokeFunction \
  --principal s3.amazonaws.com \
  --source-arn arn:aws:s3:::cafe-photos-7f3a \
  --source-account "$ACCOUNT_ID"
```

- **A role for the caller.** **EventBridge Scheduler** works the other way round: you give the
  schedule an **execution role** that it assumes, and that role's permissions policy allows
  `lambda:InvokeFunction` on your function. The function's own policy doesn't change.

## EventBridge Scheduler

> **Key idea:** a **schedule** has an **expression**, a **time zone**, a **target** and a **role**.

**Amazon EventBridge Scheduler** runs schedules for you: once at a set time, or again and again.
A recurring schedule uses a **rate expression**, such as `rate(1 hour)`, or a **cron expression**
with six fields: minutes, hours, day of month, month, day of week and year. The café's report runs
at 23:00 every day:

```text
cron(0 23 * * ? *)
```

One of the two day fields must be `?`, meaning "any". You also give a **time zone** from the IANA
database, such as `Europe/Dublin`, so the schedule follows local time, summer time included.
Without one, Scheduler uses UTC.

## Try it

You need the function and role from lesson 8.2. Scheduler invokes the function asynchronously and,
without a payload, sends an empty event; the report then counts zero orders until chapter 13
connects the database.

**Step 1. A role for the scheduler.** Save these two files. The `Condition` in the trust policy
lets Scheduler assume the role only for schedules in your own account, as AWS recommends:

```json
// cafe-report/scheduler-trust-policy.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "Service": "scheduler.amazonaws.com" },
      "Action": "sts:AssumeRole",
      "Condition": { "StringEquals": { "aws:SourceAccount": "ACCOUNT_ID" } }
    }
  ]
}
```

```json
// cafe-report/invoke-report-policy.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "lambda:InvokeFunction",
      "Resource": "arn:aws:lambda:eu-west-1:ACCOUNT_ID:function:cafe-nightly-report"
    }
  ]
}
```

**Step 2. Create the role.** `sed` fills in your account ID, as in lesson 5.3:

```bash
export AWS_REGION=eu-west-1
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
sed "s/ACCOUNT_ID/$ACCOUNT_ID/" scheduler-trust-policy.json > scheduler-trust.json
sed "s/ACCOUNT_ID/$ACCOUNT_ID/" invoke-report-policy.json > invoke-report.json
SCHED_ROLE=$(aws iam create-role \
  --role-name cafe-scheduler-role \
  --assume-role-policy-document file://scheduler-trust.json \
  --query Role.Arn --output text)
aws iam put-role-policy \
  --role-name cafe-scheduler-role \
  --policy-name invoke-nightly-report \
  --policy-document file://invoke-report.json
```

**Step 3. A test schedule.** Before trusting the nightly schedule, check the wiring with one that
runs every minute. `--flexible-time-window Mode=OFF` means "exactly on time":

```bash
FN_ARN=$(aws lambda get-function --function-name cafe-nightly-report \
  --query Configuration.FunctionArn --output text)
aws scheduler create-schedule \
  --name cafe-report-test \
  --schedule-expression 'rate(1 minute)' \
  --target Arn="$FN_ARN",RoleArn="$SCHED_ROLE" \
  --flexible-time-window Mode=OFF
```

Wait two or three minutes, then look at the logs:

```bash
aws logs tail /aws/lambda/cafe-nightly-report --since 5m
```

You see a report line for each minute, with `"orders":0`. Delete the test schedule:

```bash
aws scheduler delete-schedule --name cafe-report-test
```

**Step 4. The nightly schedule.**

```bash
aws scheduler create-schedule \
  --name cafe-nightly \
  --schedule-expression 'cron(0 23 * * ? *)' \
  --schedule-expression-timezone Europe/Dublin \
  --target Arn="$FN_ARN",RoleArn="$SCHED_ROLE" \
  --flexible-time-window Mode=OFF
aws scheduler get-schedule --name cafe-nightly \
  --query '[State,ScheduleExpression,ScheduleExpressionTimezone]'
```

The second command shows `ENABLED`, the cron expression and `Europe/Dublin`. Tomorrow morning,
`aws logs tail` with `--since 12h` shows last night's run.

**Clean up** when you've finished chapter 8; lesson 8.4 still uses the function, and the project
in lesson 13.3 creates everything again:

```bash
aws scheduler delete-schedule --name cafe-nightly
aws lambda delete-function --function-name cafe-nightly-report
aws iam delete-role-policy --role-name cafe-scheduler-role --policy-name invoke-nightly-report
aws iam delete-role --role-name cafe-scheduler-role
aws iam detach-role-policy --role-name cafe-report-role   --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam delete-role --role-name cafe-report-role
```

## Other triggers in brief

> **Key idea:** **function URLs** and **API Gateway** turn HTTPS requests into **events** for a handler.

- **S3 events:** a new object in a bucket invokes a function asynchronously, for example to resize
  menu photos.
- **Function URLs:** a dedicated HTTPS address for one function, with IAM (`AWS_IAM`) or no
  (`NONE`) authentication. Lambda converts each request into an event for the handler.
- **Amazon API Gateway:** a full API front door with routes, authorizers and throttling, invoking
  functions synchronously.

For a whole web server rather than a handler, lesson 8.5 uses a web function instead.

> **You might think:** "A schedule invokes the function, so the function's policy must allow
> `scheduler.amazonaws.com`."
>
> **Actually:** EventBridge Scheduler uses the execution role you give the schedule. Most other
> services, such as S3, are allowed in by the function's resource-based policy.

## Common mistakes

- **No time zone.** `cron(0 23 * * ? *)` without one runs at 23:00 UTC, not café time.
- **Both day fields set.** One of day-of-month and day-of-week must be `?`.
- **A role that invokes everything.** Name the function's ARN in the role's policy, not `*`.
- **Code that can't handle a repeated event.** Asynchronous invocations can retry and repeat.
- **Leaving a test schedule running.** Each run is a request you pay for.

## Recap

- Synchronous callers wait; asynchronous events are queued and retried; event source mappings poll
  batches from queues and streams.
- Services invoke a function through its resource-based policy or, for Scheduler, through a role.
- EventBridge Scheduler runs rate, cron and one-time schedules in the time zone you choose.
- Function URLs and API Gateway bring HTTPS requests to a handler.

**You now know how to make a function run on its own.** Next, lesson 8.4 tunes it: memory, timeouts
and concurrency.
