---
slug: aws-cloudtrail
title: "AWS CloudTrail"
topic: monitoring
kind: task
summary: "Who did what in the café's account: CloudTrail events, 90 days of event history, a trail that keeps everything in S3, and AWS Config in brief."
goal: "Read a CloudTrail event, find who deleted a resource in event history, create a multi-Region trail to S3, and tell management from data events."
requires: [s3-access, iam-policies]
api: ["aws cloudtrail lookup-events", "aws cloudtrail create-trail", "aws cloudtrail start-logging"]
aliases: [aws-cloudtrail-auditing]
tags: [cloudtrail, auditing, event-history, trails, aws-config, monitoring]
related: [a-leaked-access-key, cloudwatch-logs, threat-detection-and-protection, aws-organizations]
---
## Why you need it

> **Key idea:** CloudWatch shows what the **app** does; **CloudTrail** shows what **people and programs** did to the **account**.

On Monday the café's test bucket is gone. Nobody remembers deleting it. Metrics and logs from
lessons 17.1–17.2 describe the ordering app, not the account around it. The question here is
different: **who** called `DeleteBucket`, **when**, and **from where**?

**AWS CloudTrail** records actions taken in your account, whether from the console, the CLI, an
SDK or an AWS service acting for you, as **events**. It's on from the day the account is created.

## CloudTrail events

> **Key idea:** each event answers **who**, **what**, **when**, **where from** and **did it work**.

An event is a JSON record. The fields you read first:

| Field | Answers |
|---|---|
| `userIdentity` | Who: an IAM user, or a role session |
| `eventName` | What: such as `DeleteBucket` |
| `eventTime` | When, in UTC |
| `sourceIPAddress` | From where |
| `errorCode` | Failed, and why, if present |

For a role, `userIdentity` names the role and its session, so you can tell `cafe-api-role` on an
instance (lesson 12.2) from a person. This is why lesson 4.2 gave every person
their own IAM user: a shared sign-in makes every event say the same name.

CloudTrail sorts events into kinds:

- **Management events** are operations **on** resources: creating an instance, changing a security
  group, deleting a bucket, signing in to the console (`ConsoleLogin`).
- **Data events** are operations **in** resources, such as reading or writing an S3 object or
  invoking a Lambda function. There are many more of them, so they're off unless you turn them on,
  and they're charged.
- **Insights events** flag unusual activity, such as a burst of `TerminateInstances` calls; also
  off by default and charged.

## Event history

> **Key idea:** **event history** keeps **90 days** of management events per Region, free, with nothing to set up.

Every account has **event history**: a searchable, read-only record of the last 90 days of
management events in each Region. Viewing it in the CloudTrail console or with
`aws cloudtrail lookup-events` costs nothing. Its limits: one Region at a time, one account, and one
attribute to filter on, such as the event name or user name, plus a time range.

## Trails

> **Key idea:** a **trail** delivers events to an **S3 bucket**, for as long as you keep them; make it **multi-Region**.

For a record older than 90 days, or one you can analyse with other tools, create a **trail**. A
trail delivers log files to an S3 bucket, about every 5 minutes, and optionally to CloudWatch Logs
for alarms (lesson 17.3). AWS recommends **multi-Region** trails, which record every Region into
one bucket; someone starting instances in a Region the café never uses is exactly what you want to
see.

The bucket needs a **bucket policy** that lets the CloudTrail service write to it, limited to your
trail with an `aws:SourceArn` condition. With **log file integrity validation** turned on,
CloudTrail also writes signed **digest files**, so you can prove later that no log file was changed
or deleted.

Costs: CloudTrail delivers the first copy of management events at no charge; you pay for S3
storage. More trails for the same events, data events and Insights events are charged.

> **You might think:** "We have CloudTrail, so we can search all our history in one place."
>
> **Actually:** event history covers 90 days of management events, one Region at a time. Anything
> older exists only if a trail wrote it to S3. **CloudTrail Lake**, which ran SQL queries over
> events, closed to new customers on 31 May 2026; AWS points new customers to CloudWatch instead.

## AWS Config

> **Key idea:** CloudTrail records **calls**; **AWS Config** records what resources **looked like** over time.

CloudTrail tells you someone changed `cafe-db-sg`. **AWS Config** records the security group's
configuration before and after, and how it relates to other resources. **Config rules** check
resources against settings you want, such as "no bucket allows public read", and mark the ones
that don't comply. Config is charged per configuration item recorded and per rule evaluation, so
turn it on deliberately.

## Try it

You need the AWS CLI signed in as your administrative user. A trail's first copy of management
events has no CloudTrail charge; the bucket's storage is small, and step 5 deletes it.

**Step 1. Something to find.** Create and delete a bucket:

```bash
export AWS_REGION=eu-west-1
TEST="cafe-test-$RANDOM$RANDOM"
aws s3 mb "s3://$TEST"
aws s3 rb "s3://$TEST"
```

**Step 2. Find who deleted it.** Events usually appear within about 5 minutes:

```bash
aws cloudtrail lookup-events \
  --lookup-attributes AttributeKey=EventName,AttributeValue=DeleteBucket \
  --max-items 5 \
  --query 'Events[].[EventTime,Username,EventName]' --output table
```

The newest row is yours, with your IAM user's name. Add
`--query 'Events[0].CloudTrailEvent' --output text` to see the full JSON with `sourceIPAddress`.

**Step 3. A bucket for the trail,** with the policy from CloudTrail's docs:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
TRAIL_BUCKET="cafe-trail-$RANDOM$RANDOM"
TRAIL_ARN="arn:aws:cloudtrail:eu-west-1:$ACCOUNT:trail/cafe-trail"
aws s3 mb "s3://$TRAIL_BUCKET"
cat > trail-bucket-policy.json <<EOF
{ "Version": "2012-10-17", "Statement": [
  { "Sid": "AWSCloudTrailAclCheck", "Effect": "Allow",
    "Principal": { "Service": "cloudtrail.amazonaws.com" },
    "Action": "s3:GetBucketAcl", "Resource": "arn:aws:s3:::$TRAIL_BUCKET",
    "Condition": { "StringEquals": { "aws:SourceArn": "$TRAIL_ARN" } } },
  { "Sid": "AWSCloudTrailWrite", "Effect": "Allow",
    "Principal": { "Service": "cloudtrail.amazonaws.com" },
    "Action": "s3:PutObject",
    "Resource": "arn:aws:s3:::$TRAIL_BUCKET/AWSLogs/$ACCOUNT/*",
    "Condition": { "StringEquals": { "s3:x-amz-acl": "bucket-owner-full-control",
                                     "aws:SourceArn": "$TRAIL_ARN" } } } ] }
EOF
aws s3api put-bucket-policy --bucket "$TRAIL_BUCKET" \
  --policy file://trail-bucket-policy.json
```

**Step 4. The trail.** Multi-Region, with integrity validation, then start it:

```bash
aws cloudtrail create-trail --name cafe-trail \
  --s3-bucket-name "$TRAIL_BUCKET" \
  --is-multi-region-trail --enable-log-file-validation \
  --tags-list Key=Project,Value=cafe
aws cloudtrail start-logging --name cafe-trail
aws cloudtrail get-trail-status --name cafe-trail \
  --query '[IsLogging,LatestDeliveryTime]'
```

After about 10 minutes, `aws s3 ls "s3://$TRAIL_BUCKET" --recursive` lists `.json.gz` log files
under `AWSLogs/` and, after an hour, digest files.

**Step 5. Clean up.** Delete the trail first, so it stops writing, then the bucket:

```bash
aws cloudtrail delete-trail --name cafe-trail
aws s3 rb "s3://$TRAIL_BUCKET" --force
```

## Common mistakes

- **Relying on event history alone.** It forgets after 90 days; create a trail.
- **A single-Region trail.** Activity in other Regions goes unrecorded.
- **A bucket anyone in the account can delete from.** Restrict it, and turn on integrity validation.
- **Turning on every data event.** They're high volume and charged; choose the buckets and
  functions that matter.
- **Shared sign-ins.** CloudTrail can only name the identity that signed the request.

## Recap

- CloudTrail records API calls as events: who, what, when, from where, and any error.
- Management events are on by default; data and Insights events are opt-in and charged.
- Event history keeps 90 days of management events per Region, free.
- A multi-Region trail keeps every event in S3; the first copy of management events has no
  CloudTrail charge.
- AWS Config records resource configurations over time and checks them with rules.

**You now know how to find out who changed what in the café's account.** Chapter 17 is done; chapter
18 describes the whole café in files instead of commands, starting with lesson 18.1: infrastructure
as code.
