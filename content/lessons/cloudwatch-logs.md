---
slug: cloudwatch-logs
title: "CloudWatch Logs"
topic: monitoring
kind: task
summary: "Every line the café's code writes, in one place: log groups and streams, retention, the CloudWatch agent on instances, and Logs Insights queries."
goal: "Create a log group with a retention setting, send and tail log events, configure the CloudWatch agent for a systemd service, and query logs with Logs Insights."
requires: [cloudwatch-metrics, roles-for-ec2]
api: ["aws logs put-retention-policy", "aws logs tail", "aws logs start-query"]
aliases: [cloudwatch-logs-and-insights]
tags: [cloudwatch, logs, logs-insights, cloudwatch-agent, retention, monitoring]
related: [cloudwatch-metrics, cloudwatch-alarms, lambda-functions, roles-for-ec2]
---
## Why you need it

> **Key idea:** metrics say **that** something went wrong; **logs** say **what** and **why**.

At 12:40 the dashboard from lesson 17.1 shows a spike of errors from the API. Which orders failed,
and with what message? That's in the API's own output: the lines it writes with `console.log` and
`console.error`. On a single server you'd read them with `journalctl`. With an Auto Scaling group,
the instance that logged the error may already be gone.

**Amazon CloudWatch Logs** collects log lines from instances, Lambda functions, containers and AWS
services into one place, keeps them as long as you choose, and lets you search them.

## Log groups, streams and events

> **Key idea:** a **log group** holds the **streams** of one application; each stream is a **sequence** of **events** from one source.

Three levels, from small to large:

- A **log event** is one record: a time stamp and a message, such as one line from the API.
- A **log stream** is a sequence of events from the same source, such as one instance. The café's
  streams are named after instance IDs.
- A **log group** collects the streams that share settings. The café's API writes to `/cafe/api`.
  Lambda creates its own groups, such as `/aws/lambda/cafe-nightly-report` (lesson 8.2).

Settings belong to the log group: who may read it, how long it keeps events, and which
**metric filters** turn matching lines into metrics, such as a count of lines containing `ERROR`.

## Retention

> **Key idea:** by default CloudWatch Logs keeps events **forever**, and you pay to store them; **set a retention**.

A new log group's retention is **Never Expire**. The café's API logs every order, so after a year
that's a lot of stored data nobody reads. A **retention setting** tells CloudWatch Logs to delete
events older than a number of days: 1, 3, 5, 7, 14, 30, 60, 90 and so on, up to 3653 (ten years).
Deletion isn't instant; AWS says it typically happens within 72 hours of the date.

The café keeps API logs for 30 days. Receipts and audit records have their own homes (lessons 9.4
and 17.5).

Log groups also have a **log class**, chosen at creation and fixed: **Standard**, with every
feature, or **Essentials** (formerly Infrequent Access), cheaper to ingest with fewer features.

> **You might think:** "Deleting the instance deletes its logs."
>
> **Actually:** log groups and their events are separate resources. They outlive instances,
> functions and stacks, and keep costing storage until their retention removes them or you delete
> the group.

## The CloudWatch agent

> **Key idea:** on EC2, the **CloudWatch agent** ships logs and in-guest metrics; the instance's **role** lets it write.

Lambda sends its logs by itself. An EC2 instance needs the **CloudWatch agent**, which AWS
provides as a package for Amazon Linux 2023. Recent versions are built on the OpenTelemetry
Collector, so the same agent also receives traces (lesson 17.4). It needs:

1. The package: `sudo dnf install -y amazon-cloudwatch-agent`.
2. The AWS managed policy **`CloudWatchAgentServerPolicy`** on the instance's role, next to the
   policies from lesson 12.2.
3. A configuration file. The café API runs as the systemd unit `cafe-api` from lesson 6.2, so its
   `console.log` lines land in the systemd journal; the agent's `journald` section collects them:

```json
// /opt/aws/amazon-cloudwatch-agent/etc/amazon-cloudwatch-agent.json
{
  "logs": {
    "logs_collected": {
      "journald": {
        "collect_list": [
          {
            "units": ["cafe-api"],
            "log_group_name": "/cafe/api",
            "log_stream_name": "{instance_id}",
            "retention_in_days": 30
          }
        ]
      }
    }
  }
}
```

Then start the agent with that file, in the user data or a Session Manager session:

```bash
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl \
  -a fetch-config -m ec2 -s \
  -c file:/opt/aws/amazon-cloudwatch-agent/etc/amazon-cloudwatch-agent.json
```

`{instance_id}` gives every instance its own stream in `/cafe/api`. The agent can also collect files
(`files` instead of `journald`) and memory and disk metrics. For an Auto Scaling group, put the
install, the file and the start command in the launch template's user data.

## Logs Insights

> **Key idea:** **Logs Insights** queries many streams at once with a small **query language**; you pay per GB **scanned**.

`aws logs tail` and the console's **Live Tail** show events as they arrive. To answer a question,
use **CloudWatch Logs Insights**. A query is a pipeline of commands separated by `|`:

```text
fields @timestamp, @logStream, @message
| filter @message like /ERROR/
| sort @timestamp desc
| limit 20
```

That lists the 20 most recent error lines and the instance each came from. `stats` counts and
groups, for example errors per five minutes:

```text
filter @message like /ERROR/
| stats count(*) as errors by bin(5m)
```

Queries are charged by the amount of log data they scan, so narrow the time range and the log
groups. Logs Insights also accepts OpenSearch PPL and SQL if you know those.

## Try it

You need the AWS CLI signed in as your administrative user. You write events from your terminal, as
the agent would from an instance. The commands use GNU `date`, as in CloudShell.

**Step 1. The log group, with a retention setting.**

```bash
export AWS_REGION=eu-west-1
aws logs create-log-group --log-group-name /cafe/api \
  --tags Project=cafe
aws logs put-retention-policy --log-group-name /cafe/api \
  --retention-in-days 30
aws logs create-log-stream --log-group-name /cafe/api \
  --log-stream-name practice
```

**Step 2. Some events.** Time stamps are in milliseconds:

```bash
NOW=$(date +%s000)
cat > events.json <<EOF
[
  { "timestamp": $NOW, "message": "INFO order 1041 placed: latte x2" },
  { "timestamp": $NOW, "message": "ERROR order 1042 failed: database timeout" },
  { "timestamp": $NOW, "message": "INFO order 1043 placed: tea x1" }
]
EOF
aws logs put-log-events --log-group-name /cafe/api \
  --log-stream-name practice --log-events file://events.json
aws logs tail /cafe/api --since 10m
```

**Step 3. A Logs Insights query.** It runs in the background; fetch the results a few seconds later:

```bash
QID=$(aws logs start-query --log-group-names /cafe/api \
  --start-time $(date -u -d '-1 hour' +%s) --end-time $(date -u +%s) \
  --query-string 'fields @timestamp, @message | filter @message like /ERROR/' \
  --query queryId --output text)
sleep 5
aws logs get-query-results --query-id "$QID" --query 'results'
```

The result holds the one `ERROR` line. Try the same query in the console under **Logs Insights**.

**Step 4. Clean up.**

```bash
aws logs delete-log-group --log-group-name /cafe/api
```

## Common mistakes

- **No retention.** Log groups keep everything forever by default.
- **No `CloudWatchAgentServerPolicy` on the role.** The agent runs but can't write.
- **Logging secrets.** Passwords and tokens in log lines are readable by anyone who can read the
  group.
- **Querying "all log groups, last 30 days".** Logs Insights charges by data scanned.
- **Deleting a stack and forgetting its log groups.** Many log groups are created by the service,
  not the stack, and stay behind.

## Recap

- Log events form streams; streams belong to a log group, which holds the settings.
- Retention is Never Expire by default; set it per log group.
- On EC2, the CloudWatch agent ships journal lines or files, with `CloudWatchAgentServerPolicy` on
  the instance's role.
- `aws logs tail` and Live Tail follow events; Logs Insights queries them, charged per GB scanned.

**You now know where the café's log lines go and how to find the one you need.** Next, lesson 17.3
makes CloudWatch tell you when something's wrong: alarms.
