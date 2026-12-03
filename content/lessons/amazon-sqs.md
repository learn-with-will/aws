---
slug: amazon-sqs
title: "Amazon SQS"
topic: messaging-and-events
kind: task
summary: "A queue for the café's kitchen: send, receive and delete messages, the visibility timeout, a dead-letter queue for bad orders, FIFO, and a Lambda consumer."
goal: "Create an SQS queue with a dead-letter queue, send, receive and delete messages, explain visibility timeouts and FIFO queues, and process the queue with Lambda."
requires: [loose-coupling, lambda-functions]
api: ["aws sqs create-queue", "aws sqs receive-message", "aws lambda create-event-source-mapping"]
aliases: [amazon-sqs-queues]
tags: [sqs, queues, dead-letter-queue, lambda, messaging]
related: [loose-coupling, amazon-sns, lambda-triggers, memory-timeouts-and-concurrency]
---
## Why you need it

> **Key idea:** the queue **holds** each order until the kitchen has **finished** it, even if the kitchen is down for a while.

Lesson 16.1 put a queue between the order API and the kitchen. This lesson builds it with **Amazon
SQS**: a queue named `cafe-orders`, a **dead-letter queue** for orders that can't be printed, and a
Lambda function, `cafe-kitchen`, that prints each ticket (to its log, for now).

## A message's life

> **Key idea:** **receive** hides a message for the **visibility timeout**; **delete** removes it for good.

SQS doesn't delete a message when a consumer receives it. That would lose the order if the consumer
crashed halfway. Instead:

1. A producer **sends** a message, and SQS stores it.
2. A consumer **receives** it. The message stays in the queue but becomes **invisible** to other
   consumers for the **visibility timeout**: 30 seconds by default, up to 12 hours.
3. The consumer does the work and **deletes** the message, using the **receipt handle** it got
   with the message.
4. If the consumer doesn't delete it in time, the message becomes visible again and another
   receive gets it: an automatic retry.

Messages can be up to 1 MiB. A queue keeps an undeleted message for 4 days by default (from 1 minute
to 14 days) and then drops it. With **long polling**, a receive waits up to 20 seconds for a message
to arrive instead of returning empty at once, which saves requests.

## Dead-letter queues

> **Key idea:** after **maxReceiveCount** failed tries, SQS moves the message to a **dead-letter queue** instead of retrying forever.

Some messages will never succeed: a garbled order, a menu item that doesn't exist. Without a limit,
such a **poison message** comes back after every visibility timeout. A **redrive policy** on the
queue names a **dead-letter queue** (DLQ) and a **maxReceiveCount**: once a message has been received
that many times without being deleted, SQS moves it to the DLQ for a person to inspect.

The DLQ must be in the same account and Region and of the same type as its source queue. For standard
queues, SQS keeps a message's original timestamp when it moves, so AWS recommends a longer
retention on the DLQ than on the source. Once the bug is fixed, a **redrive** moves the messages back.

## Standard and FIFO queues

> **Key idea:** **standard** queues: nearly unlimited throughput, best-effort order, at least once; **FIFO** queues: strict order, exactly-once processing, lower throughput.

| | Standard | FIFO |
|---|---|---|
| Order | Best effort | First in, first out |
| Delivery | At least once | Exactly-once processing |
| Throughput | Nearly unlimited | Limited per API action |

A FIFO queue's name ends in `.fifo`, and every message needs a **message group ID**: order is kept
within each group, so the café could use one group per till. The kitchen doesn't care whether
order 1042 prints before 1041, so `cafe-orders` is a standard queue, and the consumer copes with
duplicates (lesson 16.1).

## Try it

You need the AWS CLI and lesson 8.2's `lambda-trust-policy.json`. **Cost:** SQS and Lambda charge
per request. The amounts here are tiny, but from step 5 Lambda polls the queue around the clock.
Keep the queues and the function for lessons 16.3 and 16.4; 16.4 ends by deleting everything.

**Step 1. The dead-letter queue, keeping messages for 14 days.**

```bash
export AWS_REGION=eu-west-1
DLQ_URL=$(aws sqs create-queue --queue-name cafe-orders-dlq \
  --attributes MessageRetentionPeriod=1209600 --tags Project=cafe \
  --query QueueUrl --output text)
DLQ_ARN=$(aws sqs get-queue-attributes --queue-url "$DLQ_URL" \
  --attribute-names QueueArn --query Attributes.QueueArn --output text)
```

**Step 2. The queue.** Its attributes go in a file; `DLQ_ARN` is filled in by `sed`. The redrive
policy is a JSON string inside JSON, hence the backslashes:

```json
// cafe-sqs/queue-attributes.json
{
  "VisibilityTimeout": "60",
  "ReceiveMessageWaitTimeSeconds": "20",
  "RedrivePolicy": "{\"deadLetterTargetArn\":\"DLQ_ARN\",\"maxReceiveCount\":\"3\"}"
}
```

```bash
sed "s|DLQ_ARN|$DLQ_ARN|" queue-attributes.json > queue-attributes-live.json
Q_URL=$(aws sqs create-queue --queue-name cafe-orders \
  --attributes file://queue-attributes-live.json --tags Project=cafe \
  --query QueueUrl --output text)
Q_ARN=$(aws sqs get-queue-attributes --queue-url "$Q_URL" \
  --attribute-names QueueArn --query Attributes.QueueArn --output text)
```

**Step 3. Send, receive, delete by hand.**

```bash
aws sqs send-message --queue-url "$Q_URL" \
  --message-body '{"orderId":"1042","items":[{"item":"latte","qty":2}]}'
RH=$(aws sqs receive-message --queue-url "$Q_URL" \
  --query 'Messages[0].ReceiptHandle' --output text)
aws sqs receive-message --queue-url "$Q_URL" --wait-time-seconds 2
aws sqs delete-message --queue-url "$Q_URL" --receipt-handle "$RH"
```

The second receive returns nothing after two seconds: the message is invisible while you "work" on
it. The delete removes it for good.

**Step 4. The kitchen function.** It reports any message it can't read as a **batch item failure**,
so only that message is retried. The `detail` line lets lesson 16.4 reuse it for events:

```javascript
// cafe-kitchen/index.mjs
export const handler = async (event) => {
  const batchItemFailures = [];
  for (const record of event.Records) {
    try {
      const msg = JSON.parse(record.body);
      const order = msg.detail ?? msg;
      const lines = order.items.map((i) => `${i.qty} x ${i.item}`).join(", ");
      console.log(`Ticket ${order.orderId}: ${lines}`);
    } catch (err) {
      console.error(`Cannot print ${record.messageId}: ${err.message}`);
      batchItemFailures.push({ itemIdentifier: record.messageId });
    }
  }
  return { batchItemFailures };
};
```

**Step 5. Its role, the function and the event source mapping.** The AWS managed policy
`AWSLambdaSQSQueueExecutionRole` lets Lambda read and delete messages and write logs. AWS recommends
a visibility timeout of at least six times the function's timeout: 10 seconds here, 60 on the queue.

```bash
zip kitchen.zip index.mjs
ROLE_ARN=$(aws iam create-role --role-name cafe-kitchen-role \
  --assume-role-policy-document file://lambda-trust-policy.json \
  --query Role.Arn --output text)
aws iam attach-role-policy --role-name cafe-kitchen-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaSQSQueueExecutionRole
sleep 10
aws lambda create-function --function-name cafe-kitchen --runtime nodejs24.x \
  --handler index.handler --role "$ROLE_ARN" --timeout 10 \
  --zip-file fileb://kitchen.zip --tags Project=cafe
aws lambda wait function-active-v2 --function-name cafe-kitchen
aws lambda create-event-source-mapping --function-name cafe-kitchen \
  --event-source-arn "$Q_ARN" --batch-size 10 \
  --function-response-types ReportBatchItemFailures
```

Lambda now polls the queue for you and deletes every message the function handles successfully.

**Step 6. A good order and a bad one.**

```bash
aws sqs send-message --queue-url "$Q_URL" \
  --message-body '{"orderId":"1043","items":[{"item":"tea","qty":1}]}'
aws sqs send-message --queue-url "$Q_URL" --message-body 'coffee please'
sleep 30
aws logs tail /aws/lambda/cafe-kitchen --since 5m
```

The log shows `Ticket 1043: 1 x tea` and `Cannot print …` for the second message. Every 60 seconds
the bad message comes back and fails again; after three failed receives, SQS moves it to the DLQ. A few
minutes later:

```bash
aws sqs receive-message --queue-url "$DLQ_URL" --query 'Messages[0].Body' --output text
```

It prints `coffee please`. In real life you'd fix the producer, then run
`aws sqs start-message-move-task --source-arn "$DLQ_ARN"` to send fixed messages back to their
original queue. Here, purge the DLQ instead: `aws sqs purge-queue --queue-url "$DLQ_URL"`.

> **You might think:** "A message the function received is gone from the queue."
>
> **Actually:** it's only hidden for the visibility timeout. Lambda deletes it when the function
> succeeds; if the function fails or times out, the message reappears and is tried again.

## Common mistakes

- **Forgetting to delete.** Processed messages come back after the visibility timeout.
- **A visibility timeout shorter than the work.** A second consumer gets the message while the first
  is still busy.
- **No dead-letter queue.** One poison message is retried until it expires, every timeout.
- **Failing the whole batch for one bad message.** Use `ReportBatchItemFailures`.
- **Expecting FIFO order from a standard queue.** Order is best effort only.

## Recap

- Receive hides a message for the visibility timeout; delete removes it; otherwise it's retried.
- Messages are up to 1 MiB and kept 4 days by default, up to 14.
- A redrive policy moves messages to a dead-letter queue after maxReceiveCount receives.
- Standard queues are at least once and best-effort order; FIFO queues keep order per message group.
- Lambda's event source mapping polls the queue and deletes what the function handles.

**You now know how to give the kitchen a queue.** Next, lesson 16.3 sends each order to the kitchen
and the owner at once with Amazon SNS.
