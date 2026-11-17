---
slug: amazon-sqs-queues
title: "Amazon SQS Message Queuing"
topic: integration-and-edge
kind: api
summary: "Buffer point-to-point messages using Standard queues (at-least-once) and FIFO queues (strictly ordered)."
tags: ['sqs', 'queues', 'fifo', 'dead-letter-queues']
related: ['loosely-coupled-architectures', 'amazon-sns-pubsub', 'amazon-eventbridge-event-bus']
---

> **In one line:** Amazon SQS is a fully managed message queuing service providing Standard and FIFO point-to-point buffers.

## The idea
**Amazon Simple Queue Service (Amazon SQS)** is a fully managed message queuing service that enables you to decouple and scale microservices, distributed systems, and serverless applications.

SQS Queue Types:
- **Standard Queues (Unlimited Throughput):**
  - Delivers nearly unlimited throughput (millions of messages per second).
  - **At-Least-Once Delivery:** An occasional duplicate message may be delivered; consumer applications must be **idempotent**.
  - **Best-Effort Ordering:** Messages may occasionally be delivered in a different order than sent.
- **FIFO Queues (First-In-First-Out):**
  - **Strictly Ordered Delivery:** Messages are delivered in the exact sequential order they are sent.
  - **Exactly-Once Processing:** Duplicates are automatically suppressed using Message Deduplication IDs.
  - Limited to 300 messages per second (or 3,000 per second with high-throughput batching). Queue names must end with the `.fifo` suffix.

Key Queue Mechanics:
- **Visibility Timeout (Default 30s):** When a consumer receives a message, SQS hides it from other consumers. If the consumer deletes the message before the timeout expires, it is permanently removed. If the consumer crashes, the message becomes visible again for another worker to process.
- **Dead-Letter Queue (DLQ):** Messages that fail processing a maximum number of times (`maxReceiveCount`) are moved to a DLQ for debugging.

## See it
```bash
# Create a standard SQS queue with 14-day message retention
aws sqs create-queue \
  --queue-name "OrderProcessingQueue" \
  --attributes MessageRetentionPeriod=1209600,VisibilityTimeout=60

# Send a message to the queue
aws sqs send-message \
  --queue-url https://sqs.us-east-1.amazonaws.com/123456789012/OrderProcessingQueue \
  --message-body '{"orderId": "ord_9902", "customer": "alice", "total": 85.00}'

# Receive a message from the queue using long polling (WaitTimeSeconds=20)
aws sqs receive-message \
  --queue-url https://sqs.us-east-1.amazonaws.com/123456789012/OrderProcessingQueue \
  --wait-time-seconds 20
```

> **Tip:** Always pair production SQS standard or FIFO queues with a Dead-Letter Queue (DLQ) and CloudWatch alarm to isolate poison-pill messages.

## Go deeper
**Long Polling vs Short Polling:** Short polling checks a subset of SQS storage servers and returns immediately, often returning empty responses even if messages exist. **Long Polling** (`WaitTimeSeconds > 0`, up to 20s) waits for messages to arrive before returning, dramatically reducing empty responses and lowering AWS API costs.

Event-driven architectures utilize dead-letter queues (DLQs) and automated replay capabilities to guarantee message processing reliability. When consumer microservices fail to process messages after maximum retry thresholds, messages route safely to a DLQ for inspection, preventing poison-pill messages from blocking processing pipelines while preserving operational telemetry.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Leaving visibility timeout shorter than your application processing duration; other workers will pick up and process the same message concurrently.
- Exceeding maximum message payload size; SQS messages cannot exceed 256 KB (use the S3 Extended Client Library for larger payloads).

## Remember
- Standard queues provide unlimited throughput with at-least-once delivery and best-effort ordering.
- FIFO queues guarantee strict sequential ordering and exactly-once delivery with the .fifo suffix.
- Visibility timeouts hide in-flight messages from other workers while active processing occurs.
