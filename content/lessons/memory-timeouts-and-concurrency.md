---
slug: memory-timeouts-and-concurrency
title: "Memory, timeouts and concurrency"
topic: aws-lambda
kind: concept
summary: "The settings that shape a function: memory that also buys CPU, the timeout, /tmp, environment variables, cold starts, and reserved and provisioned concurrency."
goal: "Choose memory and a timeout for a function, use /tmp and environment variables safely, explain cold starts, and pick reserved or provisioned concurrency."
requires: [lambda-functions, lambda-triggers]
api: ["aws lambda update-function-configuration", "aws lambda put-function-concurrency"]
aliases: [lambda-configuration-and-limits, cold-starts-and-concurrency]
tags: [lambda, memory, timeout, concurrency, cold-start]
related: [aws-lambda, lambda-functions, lambda-web-functions, cloudwatch-metrics]
---
## Why you need it

> **Key idea:** a few **settings** decide how fast a function runs, how long it may run and how many copies run at once.

The café's nightly report from lesson 8.2 runs with Lambda's defaults. That's fine for adding up a
few orders. But when it starts reading a month of orders from the database, it may need more time,
more speed, or protection from running too many copies at once. These are the settings that
control that, and the numbers AWS gives for them.

## Memory buys CPU

> **Key idea:** you choose **memory**, and Lambda gives **CPU** in proportion.

You set a function's **memory** between 128 MB and 10,240 MB, in 1-MB steps. The default, 128 MB,
is also the smallest. There is no separate CPU setting: Lambda's documentation says it allocates CPU
power in proportion to memory, and that at 1,769 MB a function has the equivalent of one vCPU.

So memory is the main lever for speed. A function that waits on the network gains little from more
memory; one that does real work, such as building a report, often finishes much faster. Because
you pay for duration multiplied by memory, doubling the memory can even cost less, if it more than
halves the run time. The `REPORT` line in the logs shows **Max Memory Used**: if it's close to the
setting, give the function more.

## The timeout

> **Key idea:** the **timeout** stops a run that takes too long: **3 seconds** by default, **30 minutes** at most.

The **timeout** is the longest one invocation may run. The default is 3 seconds, and you can set it
in 1-second steps up to 1,800 seconds (30 minutes) for an event function. When the time is up,
Lambda stops the function and reports a timeout error.

Choose it from how long the work really takes, with room to spare: AWS warns that a timeout close
to the average duration makes unexpected timeouts likely. Some callers also give up sooner than
your timeout: a synchronous caller may stop waiting before the function finishes.

> **You might think:** "Lambda functions can run for at most 15 minutes."
>
> **Actually:** that was the limit for years, and many articles still say so. Lambda's quotas page
> now gives 1,800 seconds (30 minutes) for event functions. Web functions (lesson 8.5) have their
> own limit per request: 30 seconds by default, up to 900 seconds.

## /tmp and environment variables

> **Key idea:** **/tmp** is scratch space per environment; **environment variables** are small settings, not secrets.

**`/tmp`** is the only folder your code may write to. You set its size between 512 MB and 10,240 MB.
It belongs to one execution environment: a warm start may find files from an earlier invocation
there, a new environment starts empty, and other environments never see it. Use it for temporary
work, never as storage.

**Environment variables** are key–value settings that the code reads with `process.env`, such as
the café's name for the report heading. All of a function's variables together may use at most
4 KB. Lambda encrypts them at rest, but anyone allowed to read the function's configuration can see
them, and AWS recommends **Secrets Manager** for passwords and keys (lesson 13.1).

Changing settings is one command; it doesn't touch the code:

```bash
aws lambda update-function-configuration \
  --function-name cafe-nightly-report \
  --memory-size 512 \
  --timeout 60 \
  --environment 'Variables={SHOP_NAME=Corner Cafe}'
```

## Cold starts

> **Key idea:** a **cold start** adds the **init** phase to a request; keep init small.

Lesson 8.1 showed that a new execution environment first runs the **init** phase: download the
code, start the runtime, run everything outside the handler. That delay is a **cold start**. For
the nightly report nobody notices. For a customer tapping "Order" it's noticeable.

What helps:

- **A small package.** Less code to download and load.
- **Setup outside the handler**, such as SDK clients and database connections, so warm starts
  reuse it.
- **Memory.** More CPU makes init faster too.
- **Provisioned concurrency** (below), when cold starts must not happen.

**SnapStart**, which restores environments from a snapshot, supports Java, Python and .NET, not
Node.js.

## Concurrency

> **Key idea:** **concurrency** is how many requests a function handles **at the same time**; the account has a shared quota per Region.

Each event function environment handles one request at a time, so ten requests at once need ten
environments: a **concurrency** of 10. All functions in a Region share the account's concurrency
quota, which you can ask AWS to raise. New accounts start with reduced Lambda quotas, which AWS
raises automatically as you use the service. When the quota is reached, Lambda **throttles**:
synchronous callers get an error (HTTP 429), and asynchronous events go back to the queue and are
retried for up to 6 hours by default.

Two settings change this for one function:

| | Reserved concurrency | Provisioned concurrency |
|---|---|---|
| What it does | Reserves a number of environments for the function, and caps it there | Keeps a number of environments initialized and ready |
| Cold starts | Still happen | Avoided for that number of requests |
| Extra charge | None | Yes, while it's configured |

Reserved concurrency also protects other things. The café's database can handle only so many
connections; reserving 5 for a function means it can never open more than 5 at once:

```bash
aws lambda put-function-concurrency \
  --function-name cafe-nightly-report \
  --reserved-concurrent-executions 1
```

For the nightly report, 1 is right: two reports running at the same time would only be a mistake.
Setting reserved concurrency to 0 stops a function from running at all, a quick emergency switch.

## Common mistakes

- **Leaving 128 MB on a CPU-heavy function.** It runs slowly and may cost more, not less.
- **A timeout far longer than the work.** A stuck call then runs, and costs, until the limit.
- **Files in `/tmp` treated as saved.** They vanish with the environment.
- **Secrets in environment variables.** Use Secrets Manager.
- **Provisioned concurrency "just in case".** It's charged all the time it's configured.

## Recap

- Memory runs from 128 MB to 10,240 MB and brings CPU with it; 1,769 MB is about one vCPU.
- The timeout is 3 seconds by default and at most 30 minutes for event functions.
- `/tmp` is per-environment scratch space; environment variables share 4 KB and aren't for secrets.
- Cold starts add the init phase; keep packages and setup small.
- Concurrency shares a Regional quota; reserved concurrency guarantees and caps it, provisioned
  concurrency keeps environments warm for a charge.

**You now know how to tune a Lambda function.** Next, lesson 8.5 runs the whole café API on Lambda
as a web function.
