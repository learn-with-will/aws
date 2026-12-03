---
slug: aws-lambda
title: "AWS Lambda"
topic: aws-lambda
kind: concept
summary: "Code that runs when something happens: functions, events, the execution environment and its three phases, event vs. web functions, and how you pay."
goal: "Explain functions and events, follow an execution environment through init, invoke and shutdown, tell event from web functions, and say what you pay for."
requires: [compute-options, iam-roles]
aliases: [serverless-computing-principles, lambda-execution-and-lifecycle]
tags: [lambda, serverless, events, execution-environment, cold-start]
related: [compute-options, lambda-functions, lambda-web-functions, memory-timeouts-and-concurrency]
---
## Why you need it

> **Key idea:** some work happens only **now and then**, and a server waiting all day for it is wasted.

Every night after closing, the café's owner wants a short sales report. Every time a new order
arrives, the kitchen wants a notice. Each job takes a second or two. Running an EC2 instance around
the clock for them (lesson 6.2) means paying for a server that does nothing for almost the whole
day, and patching it as well.

**AWS Lambda** runs your code only when something happens, on servers that AWS manages. Lesson 1.2
called this kind of service **serverless**: there are still servers, but they're not yours to look
after.

## Functions and events

> **Key idea:** a **function** is your code plus its settings; an **event** is what makes Lambda run it.

A Lambda **function** is a package of code with a few settings: the language **runtime** (such as
`nodejs24.x`), how much memory it gets and how long it may run. In the code, one exported function,
the **handler**, is the entry point. Lambda calls it with an **event**, a JSON document that
describes what happened:

```javascript
// cafe-report/index.mjs
export const handler = async (event) => {
  console.log("Event:", JSON.stringify(event));
  return { ok: true };
};
```

Events come from many places, called **triggers**: a schedule ("every night at 23:00"), a file
landing in an S3 bucket, a message in a queue, or a direct call from the CLI. Lesson 8.3 connects
the café's nightly schedule. Whatever the trigger, the handler receives an event and returns a
result.

A function also has an **execution role** (lesson 4.4): the IAM role Lambda assumes while running
your code. It decides what the code may do in AWS, such as writing logs or reading a bucket.

## The execution environment

> **Key idea:** Lambda runs your code in an **execution environment** that goes through **init**, **invoke** and **shutdown**.

When an event arrives, Lambda needs somewhere to run the handler: an **execution environment**,
a small isolated space with your runtime, your code, memory and a `/tmp` folder. Its lifecycle has
three phases:

1. **Init.** Lambda creates the environment, downloads your code, starts the runtime and runs the
   code outside the handler, such as imports and database connections. AWS limits this phase to
   10 seconds.
2. **Invoke.** Lambda calls the handler with the event. The function's **timeout** limits how long
   this may take (lesson 8.4).
3. **Shutdown.** When the environment hasn't been used for a while, Lambda removes it.

Between invocations, Lambda **freezes** the environment and keeps it for a time. If another event
arrives, it **thaws** and reuses it: a **warm start**, without the init phase. A request that needs
a new environment is a **cold start** and waits for init to finish.

```sequence
@steps
actor t: Trigger | schedule @neutral
actor l: Lambda | the service @primary
actor e: Environment | your code @green
t -> l: event
note l: no free environment
l -> e: init: runtime + code
l -> e: invoke handler(event)
e -> l: result
note e: frozen, kept for reuse
```

By default, one environment handles **one event at a time**. If ten events arrive together, Lambda
creates up to ten environments. AWS calls the number of requests being handled at once the
function's **concurrency**; lesson 8.4 shows its limits.

> **You might think:** "Lambda keeps my variables from one call to the next, so I can store the
> day's orders in memory."
>
> **Actually:** a warm environment *may* still have them, but AWS gives no guarantee. The next event
> can land in a new environment, and Lambda removes idle ones whenever it likes. Keep anything that
> matters in S3 or a database; use memory only for things you can rebuild, such as a connection.

## Event functions and web functions

> **Key idea:** **event functions** run a handler per event; **web functions** run your whole **HTTP server**.

Lambda now offers more than one kind of function, and its documentation names them:

| | Event function | Web function |
|---|---|---|
| Your code | A handler that receives events | An HTTP server that listens on a port |
| Started by | Triggers and direct calls | HTTPS requests to its endpoint |
| At once per environment | One event, by default | Many requests |
| Longest run | Up to 30 minutes per invocation | Up to 15 minutes per request |

**Event functions** are the original Lambda functions; the API, the CLI and ARNs still just say
"function". They suit the café's nightly report and kitchen notices.

**Web functions**, launched in October 2026, run an ordinary Node.js web server, such as the café
API from lesson 6.2, without rewriting it as a handler. Lambda gives it an HTTPS endpoint. Lesson
8.5 deploys the café API this way.

A third kind, **Lambda MicroVMs**, gives each user or job its own long-lived environment; the café
doesn't need it.

## Paying for Lambda

> **Key idea:** you pay for **requests** and for the **time** your code uses, not for idle servers.

For event functions, AWS charges per request and for **duration**: how long your code runs,
multiplied by the memory you gave it (measured in GB-seconds). A function that nobody calls costs
nothing. Lambda also has an always-free monthly amount on both plans (lesson 5.1).

Web functions are charged differently: per request, for the CPU time your server actually uses,
and for memory over the whole life of each environment, including idle time between requests.

For the café, a nightly report that runs for two seconds a day costs far less than a server
waiting all day. The trade-offs come later: cold starts (lesson 8.4) and time limits that make
Lambda a poor fit for jobs that run for hours.

## Common mistakes

- **Treating Lambda as a small server.** Environments come and go; keep state outside.
- **Heavy work inside the handler that could run once.** Put setup, such as creating SDK clients,
  outside the handler so warm starts reuse it.
- **Forgetting the execution role.** Code that reads S3 needs a role that allows it (lesson 8.2).
- **Choosing Lambda for long jobs.** An event function stops at its timeout; long batch work
  belongs on EC2 or in containers (chapter 14).

## Recap

- A Lambda function is code plus settings; a trigger sends it an event, and the handler runs.
- Each function has an execution role that decides what its code may do.
- Execution environments go through init, invoke and shutdown; reuse is a warm start, a new one a
  cold start.
- Event functions handle one event per environment at a time; web functions run a whole HTTP
  server with many requests per environment.
- You pay per request and for the time and memory your code uses.

**You now know what Lambda runs and when.** Next, lesson 8.2 writes the café's nightly report as a
Lambda function and runs it.
