---
slug: amazon-sns
title: "Amazon SNS"
topic: messaging-and-events
kind: task
summary: "One order, many listeners: an SNS topic that fans out to the kitchen's queue and e-mails the owner about large orders only, using a filter policy."
goal: "Create an SNS topic, subscribe a queue with raw delivery and an e-mail address with a filter policy, let the topic into the queue, and publish orders."
requires: [amazon-sqs, iam-policies]
api: ["aws sns create-topic", "aws sns subscribe", "aws sns publish"]
aliases: [amazon-sns-pubsub]
tags: [sns, pub-sub, fan-out, filter-policy, messaging]
related: [loose-coupling, amazon-sqs, amazon-eventbridge, cloudwatch-alarms]
---
## Why you need it

> **Key idea:** the API should announce an order **once**, and every part that cares should **get its own copy**.

The order API sends each order to the kitchen's queue. Now the owner wants an e-mail about every
large order, and next month the loyalty system will want orders too. If the API sends to each one
itself, every new listener means changing and redeploying the API.

With **Amazon SNS**, the API **publishes** to one **topic**, `cafe-order-placed`, and each listener
**subscribes**. Adding a listener later changes nothing in the API.

## Topics and subscriptions

> **Key idea:** a **subscription** connects a topic to one **endpoint**; SNS pushes every message to **every** subscription.

A topic has any number of **subscriptions**, each with a **protocol** and an **endpoint**:

- `sqs`: a queue (the endpoint is the queue's ARN).
- `lambda`: a function.
- `email` and `email-json`: an e-mail address.
- `https`, `sms`, `firehose` and mobile push.

Sending one message to many endpoints is **fan-out**. Some protocols need the endpoint's owner to
confirm first: an `email` subscription stays `pending confirmation` until someone clicks the link
in the e-mail AWS sends, so nobody can subscribe a stranger's address.

```flow
api: Order API | publishes once @primary
topic: cafe-order-placed | SNS topic @amber
q: cafe-orders | SQS queue (16.2) @blue
mail: Owner's e-mail | large orders only @green
api -> topic: publish
topic -> q: every order
topic -> mail: total >= 20
```

## Filter policies

> **Key idea:** a **filter policy** on a subscription lets through only the messages that **match** it.

By default every subscriber gets every message. A **filter policy** on a subscription makes SNS check
each message first and skip the ones that don't match. The policy can look at **message attributes**
(metadata sent alongside the message) or, with the **filter policy scope** `MessageBody`, at the
fields of a JSON message body. The owner's subscription only wants orders with a total of 20 or more:

```json
// cafe-sns/owner-subscription.json
{
  "FilterPolicyScope": "MessageBody",
  "FilterPolicy": "{\"total\": [{\"numeric\": [\">=\", 20]}]}"
}
```

The policy itself is JSON inside a JSON string, as with the redrive policy in lesson 16.2. Filters
can match exact strings, prefixes, number ranges, and "anything but" a value. A changed filter policy
can take up to 15 minutes to apply everywhere.

## Raw delivery to queues

> **Key idea:** without **raw message delivery**, a queue receives SNS's **envelope**, with your message as a string inside.

SNS normally wraps each message in a JSON **envelope** with its own fields (`Type`, `MessageId`,
`TopicArn`, `Message` and more), and your message is the `Message` string. The kitchen function from
lesson 16.2 expects the order itself, so the queue's subscription turns on
`RawMessageDelivery`: SNS then sends the message body as is.

## Try it

You need the queue and the `cafe-kitchen` function from lesson 16.2, Node.js, and an e-mail address
you can read. **Cost:** SNS charges per request and for some kinds of delivery; a few test messages cost next
to nothing.

**Step 1. The topic, and the queue's details.**

```bash
export AWS_REGION=eu-west-1
TOPIC_ARN=$(aws sns create-topic --name cafe-order-placed \
  --tags Key=Project,Value=cafe --query TopicArn --output text)
Q_URL=$(aws sqs get-queue-url --queue-name cafe-orders --query QueueUrl --output text)
Q_ARN=$(aws sqs get-queue-attributes --queue-url "$Q_URL" \
  --attribute-names QueueArn --query Attributes.QueueArn --output text)
```

**Step 2. Let the topic send to the queue.** A queue accepts messages from SNS only if its own
resource-based policy allows it. The condition names this one topic, so no other topic can use the
permission:

```json
// cafe-sns/queue-policy.json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Sid": "FromOrderTopic",
    "Effect": "Allow",
    "Principal": { "Service": "sns.amazonaws.com" },
    "Action": "sqs:SendMessage",
    "Resource": "Q_ARN",
    "Condition": { "ArnEquals": { "aws:SourceArn": "TOPIC_ARN" } }
  }]
}
```

The queue's `Policy` attribute is a JSON string too; one line of Node.js does the escaping:

```bash
sed -e "s|Q_ARN|$Q_ARN|" -e "s|TOPIC_ARN|$TOPIC_ARN|" queue-policy.json > queue-policy-live.json
node -e 'const fs = require("node:fs");
  fs.writeFileSync("queue-attrs.json",
    JSON.stringify({ Policy: fs.readFileSync("queue-policy-live.json", "utf8") }));'
aws sqs set-queue-attributes --queue-url "$Q_URL" --attributes file://queue-attrs.json
```

**Step 3. Subscribe the queue, with raw delivery.**

```bash
aws sns subscribe --topic-arn "$TOPIC_ARN" --protocol sqs \
  --notification-endpoint "$Q_ARN" --attributes RawMessageDelivery=true
```

**Step 4. Subscribe the owner, with the filter policy.** Use your own address:

```bash
aws sns subscribe --topic-arn "$TOPIC_ARN" --protocol email \
  --notification-endpoint owner@example.com \
  --attributes file://owner-subscription.json
```

It answers `pending confirmation`. Open the e-mail from Amazon SNS and choose **Confirm
subscription**. Then check both subscriptions:

```bash
aws sns list-subscriptions-by-topic --topic-arn "$TOPIC_ARN" \
  --query 'Subscriptions[].[Protocol,SubscriptionArn]' --output table
```

**Step 5. Publish a small and a large order.**

```bash
aws sns publish --topic-arn "$TOPIC_ARN" \
  --message '{"orderId":"1044","items":[{"item":"latte","qty":2}],"total":7}'
aws sns publish --topic-arn "$TOPIC_ARN" \
  --message '{"orderId":"1045","items":[{"item":"latte","qty":12}],"total":42}'
sleep 20
aws logs tail /aws/lambda/cafe-kitchen --since 5m
```

The kitchen's log shows tickets for both 1044 and 1045: the queue has no filter. Your inbox gets
one e-mail, for order 1045 only.

Keep the topic for lesson 16.4, which deletes everything in this chapter at the end.

> **You might think:** "SNS keeps messages until a subscriber is ready, like a queue."
>
> **Actually:** SNS pushes each message right away and retries a failing endpoint for a while; after
> that the message is gone for that subscriber, unless its subscription has a dead-letter queue.
> Put a queue behind the topic when a consumer must never miss a message.

## Common mistakes

- **No queue policy.** The subscription exists, but SNS can't deliver to the queue; nothing arrives.
- **Forgetting raw delivery.** The consumer gets SNS's envelope and fails to parse the order.
- **An unconfirmed e-mail subscription.** It stays pending and receives nothing.
- **A filter on the wrong scope.** A body filter with the default `MessageAttributes` scope never
  matches.
- **Testing a new filter policy at once.** Changes can take up to 15 minutes.

## Recap

- A topic pushes a copy of each message to every subscription: queues, functions, e-mail, HTTPS.
- E-mail subscriptions must be confirmed by the address's owner.
- Filter policies select messages by attributes or, with the `MessageBody` scope, by body fields.
- A queue needs a policy that lets the topic send; raw delivery removes SNS's envelope.
- Put a queue behind a topic when every message must be processed.

**You now know how to fan one order out to many listeners.** Next, lesson 16.4 routes the café's
events with Amazon EventBridge.
