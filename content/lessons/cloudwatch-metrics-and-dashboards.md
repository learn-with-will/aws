---
slug: cloudwatch-metrics-and-dashboards
title: "CloudWatch Metrics and Dashboards"
topic: observability-and-iac
kind: tool
summary: "Collect standard and custom service metrics, attach dimensions, and assemble visual dashboards."
tags: ['cloudwatch', 'metrics', 'dashboards', 'monitoring']
related: ['cloudwatch-alarms-and-notifications', 'cloudwatch-logs-and-insights', 'aws-cloudtrail-auditing']
---

> **In one line:** Amazon CloudWatch collects time-series telemetry metrics across all AWS services and custom applications.

## The idea
**Amazon CloudWatch** is the core monitoring, observability, and management service for AWS resources and cloud-hosted applications. It provides data and actionable insights to monitor applications, respond to system-wide performance changes, and optimize resource utilization.

CloudWatch Metrics concepts:
- **Metric:** A fundamental monitoring variable representing a time-ordered set of data points (such as `CPUUtilization`, `NetworkIn`, or `Invocations`). Metrics are kept for up to 15 months for historical trend analysis.
- **Namespace:** A container for CloudWatch metrics. AWS services use standard namespaces (e.g. `AWS/EC2`, `AWS/S3`, `AWS/Lambda`). Custom applications publish to user-defined namespaces (e.g. `MyCompany/Billing`).
- **Dimension:** A name/value pair that serves as part of the metric identity (e.g. `InstanceId=i-012345`, or `FunctionName=ProcessOrder`). You can assign up to 30 dimensions to a single metric to slice and filter telemetry.
- **Resolution:** Standard resolution metrics record data points every 1 minute. High-resolution metrics can publish data at 1-second intervals.
- **Dashboards:** Customizable web consoles that visualize metrics, alarms, and logs across Regions and accounts in a single unified view.

## See it
```bash
# Query the average CPU utilization for an EC2 instance over the past 1 hour
aws cloudwatch get-metric-data \
  --metric-data-queries '[{"Id":"m1","MetricStat":{"Metric":{"Namespace":"AWS/EC2","MetricName":"CPUUtilization","Dimensions":[{"Name":"InstanceId","Value":"i-0123456789abcdef0"}]},"Period":300,"Stat":"Average"}}]' \
  --start-time 2026-08-26T12:00:00Z \
  --end-time 2026-08-26T13:00:00Z

# Publish a custom business metric from your application
aws cloudwatch put-metric-data \
  --namespace "EcommerceApp" \
  --metric-data '[{"MetricName":"OrdersProcessed","Value":42,"Unit":"Count","Dimensions":[{"Name":"PaymentMethod","Value":"CreditCard"}]}]'
```

> **Tip:** Use high-resolution CloudWatch metrics (1-second intervals) for critical real-time microservice latency tracking during major deployment rollouts.

## Go deeper
By default, basic EC2 monitoring reports metrics at **5-minute intervals** at zero charge. Enabling **Detailed Monitoring** on EC2 increases metric frequency to **1-minute intervals** for an additional fee, allowing Auto Scaling groups to respond much faster to sudden traffic spikes.

Modern Infrastructure as Code pipelines enforce Automated Policy as Code using tools like AWS CloudFormation Guard and Open Policy Agent (OPA). By scanning templates during continuous integration builds before deployment, security teams automatically prevent insecure configurations—such as unencrypted EBS volumes or public S3 buckets—from ever reaching cloud environments.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Basic EC2 monitoring does NOT report memory (RAM) or disk space utilization; you must install the CloudWatch Unified Agent inside the OS to track RAM and disk.
- High-resolution custom metrics published at 1-second intervals incur higher ingestion charges than standard 1-minute metrics.

## Remember
- CloudWatch collects time-series performance metrics for both AWS services and custom applications.
- Dimensions are name-value pairs that identify and filter specific metric telemetry streams.
- Memory and disk utilization are OS-level metrics requiring the CloudWatch Unified Agent.
