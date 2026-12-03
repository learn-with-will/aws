---
slug: cloudwatch-metrics
title: "CloudWatch metrics"
topic: monitoring
kind: task
summary: "Numbers over time for the café: CloudWatch metrics, namespaces and dimensions, statistics and periods, a custom OrdersPlaced metric and a dashboard."
goal: "Read a metric's namespace, name and dimensions, pick a statistic and period, publish a custom metric with the CLI, and build a CloudWatch dashboard."
requires: [aws-cli, application-load-balancers]
api: ["aws cloudwatch put-metric-data", "aws cloudwatch get-metric-statistics", "aws cloudwatch put-dashboard"]
aliases: [cloudwatch-metrics-and-dashboards]
tags: [cloudwatch, metrics, dimensions, statistics, dashboards, monitoring]
related: [cloudwatch-logs, cloudwatch-alarms, tracing, auto-scaling-groups]
---
## Why you need it

> **Key idea:** you can't run what you can't **see**; **metrics** turn the café's activity into **numbers over time**.

The ordering app from lesson 13.3 is running. The owner asks simple questions: how many orders
came in over lunch? Is the site slower than yesterday? Is the database filling up? Logging in to a
server and guessing doesn't answer any of them.

**Amazon CloudWatch** is AWS's monitoring service. Its first building block is the **metric**: a
series of numbers, each with a time stamp, such as "requests per minute" or "CPU in percent". Most
AWS services send metrics to CloudWatch on their own; you add your own for business numbers.

## Metrics, namespaces and dimensions

> **Key idea:** a metric is named by its **namespace**, its **name** and its **dimensions**; change one and it's a **different** metric.

CloudWatch's docs describe a metric as a time-ordered set of **data points**. Three things identify
it:

- The **namespace** is a container that keeps metrics from different sources apart. AWS services
  use `AWS/` followed by the service: `AWS/EC2`, `AWS/ApplicationELB`, `AWS/RDS`. There is no
  default namespace for your own metrics; the café uses `Cafe`.
- The **metric name**, such as `RequestCount` or `CPUUtilization`.
- Up to 30 **dimensions**: name/value pairs that say *which* resource. The ALB's metrics carry the
  dimension `LoadBalancer` with a value like `app/cafe-alb/1234567890123456`, so the café's load
  balancer has its own `RequestCount`.

CloudWatch treats every combination of dimensions as a separate metric. Metrics live in one Region,
and you can't delete them: a metric that gets no new data expires after 15 months.

## Statistics and periods

> **Key idea:** you never read raw data points; you read a **statistic** over a **period**, such as the **Sum** per **minute**.

When you graph or query a metric, CloudWatch aggregates its data points over a **period** (60
seconds by default) using a **statistic**:

- **Sum** and **SampleCount** for things you count, such as orders or requests.
- **Average**, **Minimum** and **Maximum** for levels, such as CPU or free storage.
- **Percentiles** such as **p95**: 95% of values were below it. For response times, p95 tells you
  what slow customers experience; the average hides them.

Standard-resolution metrics, which is what AWS services send, have one data point per minute at
most. Your own metrics can be **high resolution**, down to one second. CloudWatch keeps detail for
a while and then rolls it up:

| Period | Kept for |
|---|---|
| Under 60 seconds | 3 hours |
| 60 seconds | 15 days |
| 5 minutes | 63 days |
| 1 hour | 455 days (15 months) |

Older one-minute data is still there after 15 days, but only as five-minute and hourly points.

## What AWS sends

> **Key idea:** AWS services send their metrics **for free**; what happens **inside** your instance needs an **agent**.

Some metrics that matter to the café:

- **ALB** (`AWS/ApplicationELB`): `RequestCount`, `TargetResponseTime`, `HTTPCode_Target_5XX_Count`
  (errors from the API), `HTTPCode_ELB_5XX_Count` (errors from the load balancer itself) and
  `UnHealthyHostCount`. The ALB reports in 60-second intervals, and only while requests flow.
- **EC2** (`AWS/EC2`): `CPUUtilization`, network and disk counters, every 5 minutes by default
  (**basic monitoring**). **Detailed monitoring**, every minute, costs extra.
- **RDS** (`AWS/RDS`): `CPUUtilization`, `FreeStorageSpace`, `DatabaseConnections`,
  `FreeableMemory`.

EC2 sees the instance from the outside, so it can't report memory use or free disk space inside
the operating system. The **CloudWatch agent** (lesson 17.2) collects those, as `mem_used_percent`
and `disk_used_percent`.

> **You might think:** "High CPU means the café has a problem."
>
> **Actually:** busy servers are fine. Customers notice **errors** and **slow responses**, so
> `HTTPCode_Target_5XX_Count` and the p95 of `TargetResponseTime` say more about the café than CPU.
> Lesson 17.3 alarms on those.

## Custom metrics

> **Key idea:** **business** numbers, such as orders, are **custom metrics** you publish yourself.

No AWS service knows how many lattes were ordered. The API can publish that as a **custom metric**
with the `PutMetricData` API, or write it into its logs in the **embedded metric format** and let
CloudWatch extract it. Each data point needs a namespace, a name and a value, plus an optional
**unit** such as `Count`.

For new code, CloudWatch's docs now recommend **OpenTelemetry** for custom metrics: an open
standard whose metrics CloudWatch receives on an OTLP endpoint and queries with PromQL. The
classic metrics in this lesson still work, and AWS services' own metrics, alarms and dashboards
use them. Lesson 17.4 introduces OpenTelemetry for tracing.

## Dashboards

> **Key idea:** a **dashboard** puts the café's key graphs on **one page**.

A **CloudWatch dashboard** is a page of widgets: graphs, numbers, alarms and text. You build it in
the console by dragging, or describe it in JSON with `put-dashboard`, which is how it ends up in a
template later (chapter 18). A dashboard can show metrics from several Regions.

CloudWatch has a free tier: AWS services' basic metrics are free, and a few custom metrics,
dashboards and alarms are included. Beyond that, custom metrics are charged by the hour they
receive data.

## Try it

You need the AWS CLI signed in as your administrative user. No app has to run: you publish the
café's order count from your terminal. The commands use GNU `date`, as in CloudShell.

**Step 1. Publish some orders.** Run this a few times, a minute or so apart, with different values:

```bash
export AWS_REGION=eu-west-1
aws cloudwatch put-metric-data --namespace Cafe \
  --metric-name OrdersPlaced --unit Count --value 4
```

**Step 2. Find and read the metric.** New metrics can take a few minutes to appear in lists:

```bash
aws cloudwatch list-metrics --namespace Cafe
aws cloudwatch get-metric-statistics --namespace Cafe \
  --metric-name OrdersPlaced --statistics Sum SampleCount --period 60 \
  --start-time "$(date -u -d '-1 hour' +%FT%TZ)" \
  --end-time "$(date -u +%FT%TZ)" --output table
```

Each row is one minute: `Sum` adds the orders, `SampleCount` says how many data points you sent.

**Step 3. A dashboard.** Save this as `dashboard.json`:

```json
// cafe-monitoring/dashboard.json
{
  "widgets": [
    { "type": "metric", "x": 0, "y": 0, "width": 12, "height": 6,
      "properties": {
        "title": "Orders per minute",
        "metrics": [["Cafe", "OrdersPlaced"]],
        "stat": "Sum", "period": 60, "region": "eu-west-1"
      } },
    { "type": "text", "x": 12, "y": 0, "width": 6, "height": 6,
      "properties": { "markdown": "## Corner Café\nOrders from the API." } }
  ]
}
```

```bash
aws cloudwatch put-dashboard --dashboard-name cafe \
  --dashboard-body file://dashboard.json
```

Open **CloudWatch**, **Dashboards**, **cafe** in the console: the graph shows your orders per
minute. Add a widget for the ALB's `TargetResponseTime` (p95) from the console when the app runs.

**Step 4. Clean up.** Delete the dashboard; the metric expires by itself once you stop sending:

```bash
aws cloudwatch delete-dashboards --dashboard-names cafe
```

## Common mistakes

- **Mixing dimensions.** A metric published with a dimension is a different metric from the same
  name without it; query with exactly the dimensions you published.
- **Averaging counts.** For orders or requests, use **Sum**; an average of counts says little.
- **Watching only CPU.** Errors and response times show what customers feel.
- **Expecting memory from EC2.** It comes from the CloudWatch agent.
- **Publishing a data point per request.** Each call costs; aggregate in the app and send once a
  minute.

## Recap

- A metric is a time series named by namespace, metric name and dimensions; it lives in one Region.
- You read statistics (Sum, Average, p95) over periods; detail is kept, then rolled up, for up to
  15 months.
- AWS services send metrics on their own; memory and disk inside an instance need the agent.
- Custom metrics carry business numbers; AWS now recommends OpenTelemetry for new ones.
- Dashboards put key graphs on one page, in the console or as JSON.

**You now know how to turn the café's activity into numbers you can read.** Next, lesson 17.2
collects the words behind them: CloudWatch Logs.
