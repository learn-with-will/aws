---
slug: tracing
title: "Tracing"
topic: monitoring
kind: task
summary: "Follow one order through the café's services: traces and spans, OpenTelemetry and ADOT for Node.js, AWS X-Ray and Application Signals, and why not X-Ray SDKs."
goal: "Explain traces, spans and trace context, instrument a Node.js service with ADOT without code changes, and describe how traces reach X-Ray from EC2."
requires: [cloudwatch-logs, roles-for-ec2]
api: ["aws application-signals start-discovery"]
aliases: [tracing-an-end-to-end-request]
tags: [tracing, opentelemetry, adot, x-ray, application-signals, monitoring]
related: [cloudwatch-metrics, cloudwatch-logs, loose-coupling, amazon-ecs-and-fargate]
---
## Why you need it

> **Key idea:** a **trace** shows where **one** request spent its time, across **every** service it touched.

A customer's order took four seconds. The ALB's `TargetResponseTime` (lesson 17.1) confirms the API
was slow, and the logs (lesson 17.2) show the order went through. But where did the four seconds
go: the API's own code, the database, or the kitchen printer service the API calls? Metrics
average many requests, and each log line sits in a different log group. To follow **one** request
from end to end, you need **tracing**.

## Traces and spans

> **Key idea:** a **span** is one timed step; a **trace** is the tree of spans that share a **trace ID**.

- A **span** records one piece of work: its name, start time, duration, status and attributes, such
  as the URL or the SQL statement. "API received `POST /orders`" is a span; so is "API called the
  kitchen" and "kitchen handled `POST /tickets`".
- Each span has a **parent**, except the first. The parents link spans into a tree.
- All the spans of one request share a **trace ID**, so they form one **trace**.

When the API calls the kitchen, it must pass the trace ID along, or the kitchen starts a new trace.
That's **context propagation**: the caller adds a header with the trace ID and its own span ID. The
W3C standard header is `traceparent`; AWS X-Ray uses `X-Amzn-Trace-Id`. An Application Load
Balancer adds or updates `X-Amzn-Trace-Id` on every request it forwards.

```sequence
@steps
actor a: cafe-alb | X-Amzn-Trace-Id @neutral
actor p: cafe-api | span POST /orders @primary
actor k: kitchen | span POST /tickets @blue
a -> p: POST /orders + trace ID
note p: child span: call the kitchen
p -> k: POST /tickets + same trace ID
k -> p: 201 ticket
p -> a: 201 placed
```

## OpenTelemetry and AWS X-Ray

> **Key idea:** **OpenTelemetry** collects the traces; **AWS X-Ray** stores and shows them; the **X-Ray SDKs** are in **maintenance mode**.

**AWS X-Ray** is AWS's tracing service. It receives trace data, builds a **trace map** of how
services call each other, and shows each trace as a timeline. X-Ray's own word for a span is a
**segment**.

**OpenTelemetry** (OTel) is an open-source standard for producing traces, metrics and logs: SDKs
for each language plus a **collector** that receives the data and forwards it. Instrument once, and
the same data can go to X-Ray or any other OpenTelemetry-compatible tool. **AWS Distro for
OpenTelemetry** (ADOT) is AWS's own distribution of it, set up for AWS.

For years, apps used the **X-Ray SDKs** and the **X-Ray daemon** instead. On 25 February 2026 they
entered **maintenance mode**: AWS releases only security fixes, no new features, and X-Ray's docs
recommend migrating to OpenTelemetry. The timeline gives no end date, but new code shouldn't start
on them.

> **You might think:** "Tracing means adding tracing calls all over the code."
>
> **Actually:** OpenTelemetry's **automatic instrumentation** wraps common libraries for you, such
> as Node.js's HTTP server and client, `fetch`, the AWS SDK and the PostgreSQL client. For Node.js
> you start the app with one extra `--require`, and the code stays as it is.

## Tracing on EC2

> **Key idea:** the app sends spans to the **CloudWatch agent** on `localhost`; the agent forwards them to **X-Ray** and **Application Signals**.

On the café's instances, the pieces fit together like this:

1. **Once per account**, enable **CloudWatch Application Signals**, which builds service dashboards
   from traces: requests, errors and latency per service and operation. In the console it's
   **Services**, **Start discovering your Services**; the CLI equivalent is
   `aws application-signals start-discovery`.
2. On each instance, run the **CloudWatch agent** from lesson 17.2 with a `traces` section. It
   listens for OpenTelemetry data on port 4316 and needs `CloudWatchAgentServerPolicy` on the role:

```json
// /opt/aws/amazon-cloudwatch-agent/etc/amazon-cloudwatch-agent.json
{
  "traces": { "traces_collected": { "application_signals": {} } },
  "logs": { "metrics_collected": { "application_signals": {} } }
}
```

3. Install ADOT's Node.js package in `/opt/cafe-api` and start the API through it. In the systemd
   unit from lesson 6.2, that's a working directory, so Node.js finds the package, a few
   `Environment=` lines and a new `ExecStart`:

```ini
# /etc/systemd/system/cafe-api.service (excerpt)
[Service]
WorkingDirectory=/opt/cafe-api
Environment=OTEL_RESOURCE_ATTRIBUTES=service.name=cafe-api
Environment=OTEL_AWS_APPLICATION_SIGNALS_ENABLED=true
Environment=OTEL_METRICS_EXPORTER=none
Environment=OTEL_LOGS_EXPORTER=none
Environment=OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf
Environment=OTEL_EXPORTER_OTLP_TRACES_ENDPOINT=http://localhost:4316/v1/traces
Environment=OTEL_AWS_APPLICATION_SIGNALS_EXPORTER_ENDPOINT=http://localhost:4316/v1/metrics
Environment=OTEL_TRACES_SAMPLER=xray
Environment=OTEL_TRACES_SAMPLER_ARG=endpoint=http://localhost:2000
ExecStart=/usr/bin/node-24 --require @aws/aws-distro-opentelemetry-node-autoinstrumentation/register /opt/cafe-api/server.js
```

`OTEL_TRACES_SAMPLER=xray` applies X-Ray's **sampling rules**, so not every request is traced. X-Ray's
default rule records the first request each second and five percent of the rest, which keeps the
cost down at lunchtime while still catching slow orders.

## Try it

You can see real spans on your own computer, for free: two small services, the API and the
kitchen, both started through ADOT, printing their spans to the terminal instead of sending them to
AWS. You need **Node.js 24** and npm.

**Step 1. The two services.** In a new folder `cafe-trace`:

```javascript
// cafe-trace/kitchen.js: the kitchen printer service
const http = require("node:http");
http.createServer((req, res) => {
  setTimeout(() => {                      // printing takes a moment
    res.writeHead(201, { "content-type": "application/json" });
    res.end(JSON.stringify({ ticket: Date.now() }));
  }, 120);
}).listen(8081);
```

```javascript
// cafe-trace/api.js: the café API, calling the kitchen for each order
const http = require("node:http");
const KITCHEN = process.env.KITCHEN_URL || "http://localhost:8081";
http.createServer(async (req, res) => {
  if (req.method === "POST" && req.url === "/orders") {
    const r = await fetch(`${KITCHEN}/tickets`, { method: "POST" });
    const { ticket } = await r.json();
    res.writeHead(201, { "content-type": "application/json" });
    return res.end(JSON.stringify({ status: "placed", ticket }));
  }
  res.writeHead(404).end();
}).listen(8080);
```

Neither file mentions tracing.

**Step 2. Install ADOT and start both services through it,** with spans printed to the console:

```bash
cd cafe-trace
npm init -y
npm install @aws/aws-distro-opentelemetry-node-autoinstrumentation
export OTEL_TRACES_EXPORTER=console OTEL_METRICS_EXPORTER=none OTEL_LOGS_EXPORTER=none
REG=@aws/aws-distro-opentelemetry-node-autoinstrumentation/register
OTEL_SERVICE_NAME=cafe-kitchen node --require $REG kitchen.js > kitchen.log &
OTEL_SERVICE_NAME=cafe-api node --require $REG api.js > api.log &
```

**Step 3. Place an order, then read the spans:**

```bash
curl -X POST http://localhost:8080/orders
grep -E "service.name|traceId|name: 'POST'|duration" api.log kitchen.log
```

You'll find three spans with the **same** `traceId`: the API's server span for `POST /orders`
(the longest), the API's client span for the call to the kitchen, and the kitchen's server span,
about 120 milliseconds long (durations are printed in microseconds). The kitchen's span has a
`parentSpanContext` pointing at the API's client span: the trace ID travelled in the request
headers.

**Step 4. Stop both services:** `kill %1 %2`.

On EC2 you'd leave out `OTEL_TRACES_EXPORTER=console` and set the variables from the unit file
above; the same spans then appear in the X-Ray trace map and in Application Signals.

## Common mistakes

- **Starting new code on the X-Ray SDK.** It's in maintenance mode; use OpenTelemetry.
- **A service that doesn't propagate context.** Its calls start new traces, and the tree breaks.
- **Tracing every request at high traffic.** Use sampling; traces are charged by volume.
- **No `CloudWatchAgentServerPolicy` on the instance role.** The agent can't send the spans.
- **Forgetting the `service.name`.** Every service shows up as `UnknownService`.

## Recap

- A trace is the tree of spans that one request produced, linked by a trace ID passed in headers.
- AWS X-Ray stores and shows traces; the X-Ray SDKs and daemon are in maintenance mode since
  25 February 2026.
- OpenTelemetry, in AWS's ADOT distribution, instruments Node.js without code changes.
- On EC2, the app sends spans to the CloudWatch agent, which forwards them to X-Ray and Application
  Signals.

**You now know how to follow one order through every part of the café.** Next, lesson 17.5 answers a
different question: not what the app did, but who changed the account: AWS CloudTrail.
