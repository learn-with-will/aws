---
slug: lambda-configuration-and-limits
title: "Lambda Memory and Timeout Limits"
topic: serverless
kind: technique
summary: "Configure memory up to 10 GB (scaling CPU proportionally), ephemeral disk, and the 15-minute timeout limit."
tags: ['lambda-limits', 'memory', 'timeout', 'pricing']
related: ['lambda-execution-and-lifecycle', 'cold-starts-and-concurrency', 'lambda-triggers-and-invocations']
---

> **In one line:** Lambda allocates CPU and network bandwidth proportionally to memory, up to a 15-minute execution limit.

## The idea
Configuring AWS Lambda functions requires tuning memory and timeouts to balance performance and cost:

- **Memory Allocation (128 MB to 10,240 MB / 10 GB):**
  - You configure memory in 1 MB increments.
  - **CPU scales proportionally with memory:** You do not select vCPUs directly. At 1,769 MB of memory, a Lambda function receives the equivalent of exactly **one full vCPU core**. At 10 GB, it receives 6 vCPUs.
  - Adding memory often reduces execution duration, sometimes lowering total cost because billing is calculated in GB-seconds (Memory in GB × Execution Duration in milliseconds).
- **Execution Timeout (1 second to 15 minutes / 900 seconds):**
  - Lambda terminates function execution abruptly once the timeout limit is reached.
  - The default timeout is 3 seconds; always increase this for API calls or database operations.
  - The maximum allowable execution time for a single Lambda invocation is strictly **15 minutes**.
- **Ephemeral Storage (`/tmp`):**
  - Every function includes local scratch disk storage mounted at `/tmp`, configurable from 512 MB up to 10,240 MB (10 GB). Ideal for temporary file processing, unzipping archives, and video transcoding.

## See it
```bash
# Create a Lambda function with 512 MB memory and a 30-second timeout
aws lambda create-function \
  --function-name ProcessOrderFunction \
  --runtime python3.12 \
  --role arn:aws:iam::123456789012:role/LambdaExecutionRole \
  --handler index.lambda_handler \
  --zip-file fileb://function.zip \
  --memory-size 512 \
  --timeout 30

# Update function memory to 1769 MB (1 full vCPU) for intensive tasks
aws lambda update-function-configuration \
  --function-name ProcessOrderFunction \
  --memory-size 1769
```

| Configuration Parameter | Minimum | Maximum | Default |
|---|---|---|---|
| Memory Size | 128 MB | 10,240 MB (10 GB) | 128 MB |
| Execution Timeout | 1 second | 900 seconds (15 minutes) | 3 seconds |
| Ephemeral Storage (`/tmp`) | 512 MB | 10,240 MB (10 GB) | 512 MB |
| Unzipped Deployment Package | — | 250 MB | — |

## Go deeper
The AWS Lambda Power Tuning open-source tool automates performance optimization. It runs your function across various memory configurations (from 128 MB to 10 GB) against real test events and visualizes an Pareto-optimal chart comparing execution speed against financial cost.

Serverless architectures scale asynchronously using AWS Step Functions to coordinate complex multi-step workflows. Step Functions manages state transitions, automated retries with exponential backoff, and distributed transaction rollbacks using the Saga pattern, ensuring that individual Lambda function timeouts do not compromise overall business process integrity.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Leaving timeout at the 3-second default for functions connecting to external APIs; minor network latency will cause frequent timeout crashes.
- Deploying tasks requiring continuous execution beyond 15 minutes; long-running background daemons belong on AWS Fargate or EC2.

## Remember
- Lambda scales CPU and network capacity proportionally to configured memory size.
- At 1,769 MB of memory, a Lambda function is allocated one full vCPU core.
- The maximum execution timeout for a single Lambda invocation is strictly 15 minutes.
