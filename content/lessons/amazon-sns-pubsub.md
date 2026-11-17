---
slug: amazon-sns-pubsub
title: "Amazon SNS Publish/Subscribe"
topic: integration-and-edge
kind: api
summary: "Broadcast messages to thousands of subscribers simultaneously using SNS topics and message filtering."
tags: ['sns', 'pubsub', 'fan-out', 'notifications']
related: ['amazon-sqs-queues', 'loosely-coupled-architectures', 'cloudwatch-alarms-and-notifications']
---

> **In one line:** Amazon SNS coordinates publish/subscribe message delivery, fanning out one message to multiple subscribers.

## The idea
While Amazon SQS is a point-to-point queuing service (one message is consumed by one worker), **Amazon Simple Notification Service (Amazon SNS)** is a fully managed **Publish/Subscribe (Pub/Sub)** messaging service.

SNS core components:
- **Topic:** An access point and communication channel to which publishers send messages.
- **Publisher:** An entity (application, CloudWatch alarm, S3 event) that publishes a message to an SNS topic.
- **Subscribers:** Multiple endpoints that subscribe to the topic to receive published messages automatically:
  - **Application Endpoints:** Amazon SQS queues, AWS Lambda functions, HTTP/HTTPS webhooks.
  - **Human Endpoints:** Email notifications, SMS text messages, mobile push notifications (APNs, FCM).
- **Fan-Out Architectural Pattern:** A single event published to an SNS topic is replicated and delivered in parallel to multiple SQS queues. Different microservice teams (e.g. Fraud Detection, Analytics, Shipping) subscribe their independent SQS queues to the same topic and process the event asynchronously at their own pace.

## See it
```bash
# Create an SNS topic for order events
aws sns create-topic --name "OrderPlacedTopic"

# Subscribe an email address to the topic
aws sns subscribe \
  --topic-arn arn:aws:sns:us-east-1:123456789012:OrderPlacedTopic \
  --protocol email \
  --notification-endpoint admin@example.com

# Subscribe an SQS queue to achieve the fan-out pattern
aws sns subscribe \
  --topic-arn arn:aws:sns:us-east-1:123456789012:OrderPlacedTopic \
  --protocol sqs \
  --notification-endpoint arn:aws:sqs:us-east-1:123456789012:FraudDetectionQueue

# Publish an event to the topic
aws sns publish \
  --topic-arn arn:aws:sns:us-east-1:123456789012:OrderPlacedTopic \
  --message '{"orderId": "ord_1004", "status": "APPROVED", "total": 120.00}'
```

> **Tip:** Enable message filtering policies on SNS subscriptions so consumer queues only process relevant messages, reducing dead-letter rates and compute overhead.

## Go deeper
**Message Filtering:** By default, every subscriber receives every message published to a topic. By defining an **SNS Subscription Filter Policy** (a JSON policy on the subscription), subscribers receive only messages matching specific attribute criteria (e.g. only orders where `status == "FRAUD_SUSPECTED"`), eliminating unnecessary client-side filtering.

Event-driven architectures utilize dead-letter queues (DLQs) and automated replay capabilities to guarantee message processing reliability. When consumer microservices fail to process messages after maximum retry thresholds, messages route safely to a DLQ for inspection, preventing poison-pill messages from blocking processing pipelines while preserving operational telemetry.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Email subscriptions require manual confirmation via a link sent to the inbox before messages will be delivered.
- Unlike SQS, SNS does not store or buffer messages; if an HTTP endpoint is down and has no DLQ configured, the message may be lost.

## Remember
- Amazon SNS is a pub/sub messaging service that broadcasts messages to multiple subscribers.
- The Fan-Out pattern replicates a single SNS message to multiple independent SQS queues.
- Subscription Filter Policies ensure subscribers receive only relevant subsets of messages.
