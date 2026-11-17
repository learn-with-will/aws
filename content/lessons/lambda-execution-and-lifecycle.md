---
slug: lambda-execution-and-lifecycle
title: "AWS Lambda Execution Model"
topic: serverless
kind: concept
summary: "Understand how Lambda provisions execution environments, invokes handlers, and processes events."
tags: ['lambda', 'handler', 'execution-environment', 'python']
related: ['serverless-computing-principles', 'lambda-configuration-and-limits', 'cold-starts-and-concurrency']
---

> **In one line:** Lambda runs event-driven code inside ephemeral microVM execution environments triggered by AWS events.

## The idea
**AWS Lambda** is the premier serverless compute service. You upload your application code as a ZIP archive or container image, and Lambda automatically runs your code in response to events, managing all execution compute capacity.

The Lambda Execution Model:
- **Function Handler:** The entry-point method in your code that Lambda invokes when the function executes. It receives two primary arguments:
  - **`event`:** A JSON-formatted document containing data from the event source (e.g. an HTTP request body, S3 bucket metadata, or an SQS message batch).
  - **`context`:** An object providing runtime information about the invocation (function name, memory limit, remaining execution time, CloudWatch log stream).
- **Execution Environment Lifecycle:**
  1. **Init Phase:** Lambda downloads the function code, boots a lightweight microVM (using AWS Firecracker), initializes the runtime, and executes code outside the handler.
  2. **Invoke Phase:** Lambda invokes the handler method, passing the event and context.
  3. **Shutdown Phase:** If no new events arrive, the execution environment remains frozen temporarily for reuse, and is eventually terminated.

## See it
```python
import json
import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialization code runs ONCE during the Init Phase (outside the handler)
# Ideal for establishing reusable database connection pools or loading models
DB_CONNECTION = "established_cached_connection"

def lambda_handler(event, context):
    logger.info(f"Received event: {json.dumps(event)}")
    
    # Context object provides runtime metadata
    remaining_ms = context.get_remaining_time_in_millis()
    logger.info(f"Remaining execution time: {remaining_ms}ms")
    
    # Process event payload and return HTTP API response
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"message": "Order processed successfully", "status": "CONFIRMED"})
    }
```

> **Tip:** Initialize database connection pools and SDK clients outside the Lambda handler function so subsequent "warm" invocations reuse established connections.

## Go deeper
Code placed outside the `lambda_handler` method is executed only during the cold start Init Phase. If the execution environment is reused for subsequent invocations ("warm starts"), this global state persists. Initializing database connections, SDK clients, and static configuration outside the handler avoids redundant setup overhead on every request.

Serverless architectures scale asynchronously using AWS Step Functions to coordinate complex multi-step workflows. Step Functions manages state transitions, automated retries with exponential backoff, and distributed transaction rollbacks using the Saga pattern, ensuring that individual Lambda function timeouts do not compromise overall business process integrity.

## Watch out
- Lambda execution environments are completely stateless; never assume files saved to local disk (/tmp) persist across future invocations.
- Failing to handle runtime exceptions inside the handler will cause Lambda to retry asynchronous events automatically, potentially processing duplicate records.

## Remember
- Lambda invokes a specific handler function passing event and context objects.
- Code outside the handler executes once during the Init Phase and persists across warm invocations.
- Lambda execution environments are temporary and inherently stateless.
