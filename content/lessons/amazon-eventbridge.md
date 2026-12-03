---
slug: amazon-eventbridge
title: "Amazon EventBridge"
topic: messaging-and-events
kind: task
summary: "Route events by what they contain: event buses, rules and event patterns, the café's own OrderPlaced events, AWS's events about your resources, and Pipes."
goal: "Describe an event's fields, create a custom event bus with a rule and an SQS target, write and test event patterns, and say when Scheduler and Pipes fit."
requires: [amazon-sns, lambda-triggers]
api: ["aws events put-rule", "aws events put-targets", "aws events put-events"]
aliases: [amazon-eventbridge-event-bus]
tags: [eventbridge, events, event-patterns, rules, pipes]
related: [loose-coupling, amazon-sqs, lambda-triggers, aws-cloudtrail]
---
## Why you need it

> **Key idea:** SNS asks "who **subscribed**?"; EventBridge asks "who cares about **this kind of event**?"

The café now sells through the website and at the till, and both report each sale as an event. The
kitchen only prints web orders (the till prints its own tickets). Another team wants to hear when
any EC2 instance stops. Sorting events by their content, from the café's own code and from AWS
itself, is the job of **Amazon EventBridge**.

## Events

> **Key idea:** every event is a JSON object with the same **top-level fields**; your data goes in **detail**.

AWS services and your own code send events in one shape. This is EC2 reporting an instance change,
from EventBridge's documentation (some fields left out):

```json
{
  "version": "0",
  "detail-type": "EC2 Instance State-change Notification",
  "source": "aws.ec2",
  "account": "111122223333",
  "time": "2026-12-03T18:43:48Z",
  "region": "eu-west-1",
  "resources": ["arn:aws:ec2:eu-west-1:111122223333:instance/i-1234567890abcdef0"],
  "detail": { "instance-id": "i-1234567890abcdef0", "state": "stopped" }
}
```

`source` says who sent it, `detail-type` what kind of event it is, and `detail` holds the data,
in any shape the sender chooses. The café's events use the source `cornercafe.orders` and the
detail type `OrderPlaced`.

## Buses and rules

> **Key idea:** a **rule** on a **bus** matches events with an **event pattern** and sends them to up to **five targets**.

- An **event bus** receives events. The **default event bus** in each account and Region receives
  events from AWS services. You create **custom event buses**, such as `cafe-events`, for your own.
- A **rule** belongs to one bus. It has an **event pattern** and up to five **targets**: Lambda
  functions, SQS queues, SNS topics, Step Functions and many more.
- An event that matches no rule is simply dropped; one that matches several rules goes to all of
  them.

A target must allow EventBridge in, as the queue allowed SNS in lesson 16.3: the queue's policy names
the service principal `events.amazonaws.com` and the rule's ARN.

Since September 2026, EventBridge has two kinds of custom bus. The one with rules and targets, used
here, is now shown as **Custom Event Bus - Classic**. The newer **Custom Event Bus** routes events to
**subscribers** that each team creates, keeps every event for 1 to 365 days so a subscriber can
replay them, and can deliver in order. It has its own CLI command, `aws eventsv2`. Both are
available; the classic bus is the simpler place to learn rules and patterns.

## Event patterns

> **Key idea:** a pattern lists **fields** and **allowed values**: **every** field must match, and **any one** value in a list is enough.

The kitchen's rule wants web orders only:

```json
// cafe-events/web-orders-pattern.json
{
  "source": ["cornercafe.orders"],
  "detail-type": ["OrderPlaced"],
  "detail": { "channel": ["web"] }
}
```

Fields not named in the pattern don't matter. Values are always lists: `["web", "app"]` would match
either. Patterns can also match prefixes, number ranges, "anything but" a value, and whether a field
exists at all.

## Try it

You need lesson 16.2's queue and function and lesson 16.3's `queue-policy.json`. **Cost:**
EventBridge charges per custom event you publish; a few test events cost next to nothing.

**Step 1. The bus and the rule.**

```bash
export AWS_REGION=eu-west-1
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
aws events create-event-bus --name cafe-events --tags Key=Project,Value=cafe
RULE_ARN=$(aws events put-rule --name cafe-web-orders --event-bus-name cafe-events \
  --event-pattern file://web-orders-pattern.json --query RuleArn --output text)
Q_URL=$(aws sqs get-queue-url --queue-name cafe-orders --query QueueUrl --output text)
Q_ARN=$(aws sqs get-queue-attributes --queue-url "$Q_URL" \
  --attribute-names QueueArn --query Attributes.QueueArn --output text)
TOPIC_ARN="arn:aws:sns:$AWS_REGION:$ACCOUNT_ID:cafe-order-placed"
```

`TOPIC_ARN` is lesson 16.3's topic, needed again for the queue policy.

**Step 2. Let the rule send to the queue.** Add a second statement to `queue-policy.json`, after the
first one inside `"Statement": [ … ]`:

```json
{
  "Sid": "FromWebOrdersRule",
  "Effect": "Allow",
  "Principal": { "Service": "events.amazonaws.com" },
  "Action": "sqs:SendMessage",
  "Resource": "Q_ARN",
  "Condition": { "ArnEquals": { "aws:SourceArn": "RULE_ARN" } }
}
```

Then apply it as in lesson 16.3, with one more `sed` expression:

```bash
sed -e "s|Q_ARN|$Q_ARN|g" -e "s|TOPIC_ARN|$TOPIC_ARN|" -e "s|RULE_ARN|$RULE_ARN|" \
  queue-policy.json > queue-policy-live.json
node -e 'const fs = require("node:fs");
  fs.writeFileSync("queue-attrs.json",
    JSON.stringify({ Policy: fs.readFileSync("queue-policy-live.json", "utf8") }));'
aws sqs set-queue-attributes --queue-url "$Q_URL" --attributes file://queue-attrs.json
aws events put-targets --rule cafe-web-orders --event-bus-name cafe-events \
  --targets Id=kitchen-queue,Arn="$Q_ARN"
```

**Step 3. Publish a web order and a till order.** `Detail` is a JSON string, so its quotes are
escaped once more:

```json
// cafe-events/orders.json
[
  { "EventBusName": "cafe-events", "Source": "cornercafe.orders", "DetailType": "OrderPlaced",
    "Detail": "{\"orderId\":\"1046\",\"channel\":\"web\",\"items\":[{\"item\":\"tea\",\"qty\":3}]}" },
  { "EventBusName": "cafe-events", "Source": "cornercafe.orders", "DetailType": "OrderPlaced",
    "Detail": "{\"orderId\":\"1047\",\"channel\":\"till\",\"items\":[{\"item\":\"mocha\",\"qty\":1}]}" }
]
```

```bash
aws events put-events --entries file://orders.json --query FailedEntryCount
sleep 20
aws logs tail /aws/lambda/cafe-kitchen --since 5m
```

`FailedEntryCount` is `0`: the bus accepted both. The log shows `Ticket 1046: 3 x tea` and nothing
for 1047, which matched no rule. The queue received the whole event, and the kitchen function read
the order from its `detail` field, the line lesson 16.2 added for this.

**Step 4. Test a pattern for AWS's own events.** `test-event-pattern` checks a pattern against a
sample event without creating anything. Save the EC2 event above as `ec2-event.json`, with an
`"id"` field added (any UUID): `test-event-pattern` requires `id`, `account`, `source`, `time`,
`region`, `resources` and `detail-type`. Then save this pattern:

```json
// cafe-events/ec2-stopped-pattern.json
{
  "source": ["aws.ec2"],
  "detail-type": ["EC2 Instance State-change Notification"],
  "detail": { "state": ["stopped", "terminated"] }
}
```

```bash
aws events test-event-pattern --event-pattern file://ec2-stopped-pattern.json \
  --event file://ec2-event.json
```

It prints `"Result": true`. A rule with this pattern belongs on the **default** bus, where EC2's
events arrive, and could send each match to an SNS topic that e-mails the person on duty.

**Step 5. Clean up chapter 16.**

```bash
aws events remove-targets --rule cafe-web-orders --event-bus-name cafe-events --ids kitchen-queue
aws events delete-rule --name cafe-web-orders --event-bus-name cafe-events
aws events delete-event-bus --name cafe-events
aws sns delete-topic --topic-arn "$TOPIC_ARN"
UUID=$(aws lambda list-event-source-mappings --function-name cafe-kitchen \
  --query 'EventSourceMappings[0].UUID' --output text)
aws lambda delete-event-source-mapping --uuid "$UUID"
aws lambda delete-function --function-name cafe-kitchen
aws logs delete-log-group --log-group-name /aws/lambda/cafe-kitchen
aws iam detach-role-policy --role-name cafe-kitchen-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaSQSQueueExecutionRole
aws iam delete-role --role-name cafe-kitchen-role
aws sqs delete-queue --queue-url "$Q_URL"
aws sqs delete-queue --queue-url "$(aws sqs get-queue-url --queue-name cafe-orders-dlq \
  --query QueueUrl --output text)"
```

Deleting the topic also deletes its subscriptions.

## Schedules and Pipes

> **Key idea:** **Scheduler** creates events on a timetable; **Pipes** connect **one** source to **one** target.

Two more parts of EventBridge cover other shapes of work:

- **EventBridge Scheduler** (lesson 8.3) invokes a target at set times; the café's nightly report
  uses it.
- **EventBridge Pipes** connect one source, such as an SQS queue or a DynamoDB stream, to one target,
  with optional filtering, **enrichment** (calling a function or API to add data) and transformation
  on the way. A pipe could, for example, read the loyalty table's changes and send each new card to
  a welcome-mail function, with no glue code. Buses route many to many; pipes are point to point.

> **You might think:** "A rule with no matching events must be broken."
>
> **Actually:** EventBridge drops events that match no rule without an error. When nothing arrives,
> test the pattern with `test-event-pattern` against a real event first.

## Common mistakes

- **A rule on the wrong bus.** AWS service events arrive on the default bus, not on `cafe-events`.
- **Values that aren't lists.** `"source": "aws.ec2"` is invalid; write `["aws.ec2"]`.
- **No permission on the target.** The rule matches but the queue rejects the message; check the
  queue policy names `events.amazonaws.com` and the rule's ARN.
- **Forgetting the `detail` wrapper.** Targets receive the whole event, not just your data.

## Recap

- Events share top-level fields; `source` and `detail-type` describe them, `detail` holds the data.
- Buses receive events; rules match them with event patterns and send them to up to five targets.
- AWS service events arrive on the default bus; the café's own events go to `cafe-events`.
- Targets need a resource-based policy or a role that lets EventBridge in.
- Scheduler runs things on a timetable; Pipes connect one source to one target.

**You now know how to route the café's events.** Next, chapter 17 watches the café at work: lesson
17.1 introduces CloudWatch metrics.
