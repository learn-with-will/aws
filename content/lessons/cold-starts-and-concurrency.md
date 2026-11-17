---
slug: cold-starts-and-concurrency
title: "Cold Starts and Concurrency Control"
topic: serverless
kind: technique
summary: "Minimize cold start latency using provisioned concurrency and control throughput with reserved concurrency."
tags: ['cold-starts', 'concurrency', 'performance', 'optimization']
related: ['lambda-execution-and-lifecycle', 'lambda-configuration-and-limits', 'serverless-computing-principles']
---

> **In one line:** Cold starts occur during initial container initialization; provisioned concurrency eliminates cold start latency.

## The idea
Understanding Lambda concurrency and cold starts is essential for building latency-sensitive serverless applications:

- **What is a Cold Start?**
  - When an event triggers a function and no idle execution environment exists, Lambda must download the code, initialize the runtime, and execute global initialization code. This initialization delay is called a **Cold Start** (typically 100 ms to 1 second).
  - Subsequent requests routed to this active environment are **Warm Starts** and execute in single-digit milliseconds.
- **Concurrency Types:**
  - **Unreserved / Account Concurrency:** By default, an AWS account has a Regional concurrency pool of **1,000 concurrent executions** shared across all functions.
  - **Reserved Concurrency:** Guarantees a dedicated slice of concurrency for a critical function, preventing other functions from starving it. It also acts as a ceiling to prevent runaway scaling from overwhelming downstream databases.
  - **Provisioned Concurrency:** Pre-initializes a requested number of execution environments 24/7. Functions respond instantly with **zero cold start latency**, ideal for customer-facing interactive web APIs.

## See it
```bash
# Set Reserved Concurrency to 100 (guarantees capacity and caps maximum throughput)
aws lambda put-function-concurrency \
  --function-name ProcessOrderFunction \
  --reserved-concurrent-executions 100

# Configure Provisioned Concurrency to keep 20 warm environments ready for immediate invocation
aws lambda put-provisioned-concurrency-config \
  --function-name ProcessOrderFunction \
  --qualifier LIVE \
  --provisioned-concurrent-executions 20
```

| Concurrency Model | Cold Start Latency | Cost Model | Best Use Case |
|---|---|---|---|
| Standard On-Demand | Occasional (100–800 ms) | Standard pay-per-request | Asynchronous processing, background jobs |
| Reserved Concurrency | Occasional (100–800 ms) | Standard pay-per-request | Protecting downstream DBs from overload |
| Provisioned Concurrency | **Zero (single-digit ms)** | Hourly fee per warm instance + execution | Low-latency interactive customer REST APIs |

## Go deeper
To minimize cold start duration without paying for Provisioned Concurrency: 1) Keep deployment packages small by pruning unused dependencies, 2) Choose compiled or fast-booting runtimes (Node.js or Python have much faster cold starts than Java or .NET), and 3) Minimize heavy SDK initialization in global scope.

Serverless architectures scale asynchronously using AWS Step Functions to coordinate complex multi-step workflows. Step Functions manages state transitions, automated retries with exponential backoff, and distributed transaction rollbacks using the Saga pattern, ensuring that individual Lambda function timeouts do not compromise overall business process integrity.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Setting Reserved Concurrency to 0 blocks all invocations, acting as an emergency kill-switch.
- Provisioned Concurrency incurs an ongoing hourly fee while active, re-introducing baseline operational costs.

## Remember
- Cold starts occur when Lambda initializes a new execution environment for an incoming request.
- Reserved Concurrency guarantees dedicated capacity and caps maximum function concurrency.
- Provisioned Concurrency keeps execution environments pre-initialized, eliminating cold start latency.
