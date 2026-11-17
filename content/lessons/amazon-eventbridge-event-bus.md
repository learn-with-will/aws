---
slug: amazon-eventbridge-event-bus
title: "Amazon EventBridge Serverless Event Bus"
topic: integration-and-edge
kind: pattern
summary: "Connect applications using event buses, declarative rules, SaaS partner integrations, and schema registries."
tags: ['eventbridge', 'event-bus', 'event-driven', 'rules']
related: ['amazon-sns-pubsub', 'amazon-sqs-queues', 'loosely-coupled-architectures']
---

> **In one line:** Amazon EventBridge is a serverless event bus that routes events between AWS services, SaaS apps, and microservices.

## The idea
**Amazon EventBridge** is a serverless event bus service that makes it easy to connect applications together using data from your own applications, integrated Software-as-a-Service (SaaS) applications, and AWS services.

EventBridge architecture components:
- **Event Bus:** A pipeline that receives events. Every AWS account includes a **default event bus** that automatically receives events from all AWS services (e.g. EC2 instance state changes, S3 bucket notifications, GuardDuty findings). You can also create custom event buses.
- **Event:** A real-time JSON statement recording a change in state or environment.
- **Rules:** Evaluates incoming events matching declarative JSON **Event Patterns**. When an event matches a rule pattern, EventBridge routes it to specified targets.
- **Targets:** Over 25 AWS services, including AWS Lambda, Amazon SQS, Amazon SNS, AWS Step Functions, and API destinations (external third-party HTTP endpoints).
- **Scheduled Rules (Cron):** Replaces legacy CloudWatch Events cron triggers to execute automated tasks on schedules.

## See it
```json
{
  "source": ["aws.ec2"],
  "detail-type": ["EC2 Instance State-change Notification"],
  "detail": {
    "state": ["stopped", "terminated"]
  }
}
```

```bash
# Create an EventBridge rule matching stopped EC2 instances
aws events put-rule \
  --name "NotifyOnEC2Stopped" \
  --event-pattern file://event-pattern.json \
  --state ENABLED

# Add an SNS topic as the target for the rule
aws events put-targets \
  --rule "NotifyOnEC2Stopped" \
  --targets "Id"="1","Arn"="arn:aws:sns:us-east-1:123456789012:OperationsAlerts"
```

> **Tip:** Use content-based filtering in EventBridge rules so consumer services only receive the exact event payloads they care about, minimizing unnecessary Lambda invocations.

## Go deeper
EventBridge includes a **Schema Registry** that automatically discovers and registers the structure (schemas) of events passing through your event buses. Developers can download code bindings for Java, Python, or TypeScript directly into their IDEs, generating strongly-typed objects for cloud events.

Event-driven architectures utilize dead-letter queues (DLQs) and automated replay capabilities to guarantee message processing reliability. When consumer microservices fail to process messages after maximum retry thresholds, messages route safely to a DLQ for inspection, preventing poison-pill messages from blocking processing pipelines while preserving operational telemetry.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- EventBridge is optimized for event routing; for simple high-throughput fan-out without filtering, SNS is often more cost-effective.
- Event patterns are case-sensitive and must match JSON structure precisely; mismatched casing drops events silently without routing.

## Remember
- Amazon EventBridge is a serverless event bus routing events based on JSON rule patterns.
- The default event bus automatically ingests state-change events from all AWS services.
- EventBridge integrates natively with third-party SaaS partners like Datadog, PagerDuty, and Zendesk.
