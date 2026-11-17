---
slug: cloudwatch-alarms-and-notifications
title: "CloudWatch Alarms and Alerting"
topic: observability-and-iac
kind: technique
summary: "Monitor threshold metrics, evaluate OK/ALARM/INSUFFICIENT_DATA states, and trigger SNS alerts."
tags: ['alarms', 'alerting', 'sns', 'cloudwatch']
related: ['cloudwatch-metrics-and-dashboards', 'amazon-sns-pubsub', 'asg-scaling-policies']
---

> **In one line:** CloudWatch Alarms watch metric thresholds and trigger automated actions when values exceed defined boundaries.

## The idea
Monitoring data is only useful if it drives automated operational response. **CloudWatch Alarms** continuously watch a single metric or math expression over time and execute one or more automated actions when the metric breaches a defined threshold.

CloudWatch Alarm States:
1. **`OK`:** The metric is within acceptable, normal threshold bounds.
2. **`ALARM`:** The metric has breached the specified threshold for the required evaluation periods.
3. **`INSUFFICIENT_DATA`:** The alarm has just started, the metric is unavailable, or not enough data points exist to determine status.

Automated Alarm Actions:
- **Notification:** Dispatches a message to an **Amazon SNS topic**, which emails on-call engineers, sends an SMS, or posts an alert into Slack or PagerDuty.
- **Auto Scaling:** Triggers an Auto Scaling group policy to scale out or scale in instances.
- **EC2 Actions:** Automatically reboots, stops, terminates, or **recovers** an impaired EC2 instance. The EC2 recover action moves an instance to a new physical host if underlying hardware fails while preserving its IP address and EBS volumes.

## See it
```bash
# Create an alarm that fires when CPU exceeds 80% for two consecutive 5-minute periods
aws cloudwatch put-metric-alarm \
  --alarm-name "HighCPUUtilization-WebServer" \
  --alarm-description "Trigger alarm when CPU exceeds 80% for 10 minutes" \
  --metric-name CPUUtilization \
  --namespace AWS/EC2 \
  --statistic Average \
  --period 300 \
  --threshold 80 \
  --comparison-operator GreaterThanThreshold \
  --evaluation-periods 2 \
  --dimensions Name=InstanceId,Value=i-0123456789abcdef0 \
  --alarm-actions arn:aws:sns:us-east-1:123456789012:ops-team-alerts
```

| Alarm Element | Configuration Example | Purpose |
|---|---|---|
| Period | 300 seconds (5 min) | The duration of each evaluated metric slice |
| Evaluation Periods | 2 | Number of consecutive periods required to trigger ALARM |
| Datapoints to Alarm | 2 out of 2 | Supports "M out of N" evaluation logic |
| Comparison Operator | GreaterThanOrEqualToThreshold | Threshold boundary logic |

## Go deeper
**Composite Alarms** allow you to create alarms that monitor the states of multiple other alarms using Boolean logic (`AND`, `OR`, `NOT`). For example, you can create a composite alarm that fires only if `HighCPU` AND `HighLatency` are true, preventing alert fatigue caused by transient false positives.

Modern Infrastructure as Code pipelines enforce Automated Policy as Code using tools like AWS CloudFormation Guard and Open Policy Agent (OPA). By scanning templates during continuous integration builds before deployment, security teams automatically prevent insecure configurations—such as unencrypted EBS volumes or public S3 buckets—from ever reaching cloud environments.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Configuring an evaluation period of 1 period for noisy metrics causes alarm flapping and pager fatigue.
- Ensure the alarm action ARN points to a verified SNS topic subscription; unconfirmed email subscriptions silently drop alerts.

## Remember
- CloudWatch Alarms transition between OK, ALARM, and INSUFFICIENT_DATA states.
- Alarms can trigger SNS notifications, Auto Scaling actions, and EC2 instance recovery.
- Composite alarms combine multiple metric conditions to prevent false-alarm fatigue.
