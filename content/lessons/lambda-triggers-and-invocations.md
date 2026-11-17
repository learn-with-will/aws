---
slug: lambda-triggers-and-invocations
title: "Lambda Triggers and Invocation Models"
topic: serverless
kind: pattern
summary: "Process events via synchronous calls (API Gateway), asynchronous queues (S3/SNS), and polling streams."
tags: ['triggers', 'invocation-models', 'api-gateway', 'event-driven']
related: ['lambda-execution-and-lifecycle', 'lambda-permissions-and-execution-roles', 'amazon-sqs-queues']
---

> **In one line:** Lambda supports synchronous request-response, asynchronous event queues, and poll-based stream invocations.

## The idea
AWS Lambda integrates with over 200 AWS services. The way Lambda is triggered falls into three distinct **Invocation Models**:

1. **Synchronous Invocation (Request-Response):**
   - The caller invokes the function and waits for the function to execute and return a response.
   - The caller receives the HTTP response or error directly.
   - Example Services: **Amazon API Gateway**, Application Load Balancer, AWS SDK direct invoke.
   - Error Handling: Errors must be caught and handled by the calling client; Lambda does not retry automatically.
2. **Asynchronous Invocation (Event):**
   - The caller submits the event to Lambda and immediately receives an HTTP 202 Accepted response. The caller does not wait for execution to complete.
   - Lambda places the event in an internal managed queue and processes it asynchronously.
   - Example Services: **Amazon S3** (object created event), **Amazon SNS**, Amazon EventBridge.
   - Built-in Retries: Lambda automatically retries failed events twice before routing them to a Dead-Letter Queue (DLQ).
3. **Poll-Based / Event Source Mapping:**
   - Lambda polls the service on your behalf, reads records in batches, and invokes your function with the payload.
   - Example Services: **Amazon SQS**, Amazon Kinesis Data Streams, Amazon DynamoDB Streams.

## See it
| Invocation Model | Invocation Type Flag | Common AWS Services | Automatic Retries on Failure |
|---|---|---|---|
| Synchronous | `RequestResponse` | API Gateway, ALB, Lex, Cognito | None (caller must retry) |
| Asynchronous | `Event` | S3, SNS, EventBridge, CloudWatch | Yes (2 automated retries, then DLQ) |
| Poll-Based (Event Source Mapping) | Internal Poller | SQS, Kinesis, DynamoDB Streams | SQS: retries until message visibility/DLQ |

```bash
# Asynchronously invoke a function (caller receives HTTP 202 Accepted immediately)
aws lambda invoke \
  --function-name ProcessOrderFunction \
  --invocation-type Event \
  --payload '{"orderId": "ord_1003"}' \
  output.txt
```

## Go deeper
With SQS Event Source Mapping, Lambda polls the queue using long polling and dynamically scales the number of polling execution environments (up to 1,000 concurrent instances) to match the queue's message volume, scaling down automatically as the queue drains.

Serverless architectures scale asynchronously using AWS Step Functions to coordinate complex multi-step workflows. Step Functions manages state transitions, automated retries with exponential backoff, and distributed transaction rollbacks using the Saga pattern, ensuring that individual Lambda function timeouts do not compromise overall business process integrity.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Configuring an S3 object-created event trigger to a Lambda function that writes a new object back to the SAME bucket prefix creates an infinite recursive loop.
- Failing to configure a Dead-Letter Queue (DLQ) for asynchronous triggers; discarded events after two retries are permanently lost.

## Remember
- Synchronous invocations wait for the function response and do not retry automatically.
- Asynchronous invocations queue events, return immediately, and retry failed executions twice.
- Event Source Mapping polls stream and queue services like SQS and DynamoDB Streams on your behalf.
