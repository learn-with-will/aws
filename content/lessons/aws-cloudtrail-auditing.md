---
slug: aws-cloudtrail-auditing
title: "AWS CloudTrail API Governance"
topic: observability-and-iac
kind: tool
summary: "Record who made what API call and when across AWS accounts with multi-region CloudTrail trails."
tags: ['cloudtrail', 'audit', 'governance', 'api-history']
related: ['cloudwatch-logs-and-insights', 'cloudwatch-metrics-and-dashboards', 'defense-in-depth-on-aws']
---

> **In one line:** AWS CloudTrail records an immutable audit history of all API calls made in your AWS account.

## The idea
When a security breach occurs or an infrastructure component disappears, the first question is always: *"Who did that, and when?"* **AWS CloudTrail** answers this question by recording an immutable audit trail of API calls made across your AWS account.

Every action taken through the AWS Management Console, AWS CLI, SDKs, or internal service calls generates a CloudTrail **Event**.

A CloudTrail event captures:
- **Identity:** The IAM user, role, or federated identity that made the call.
- **Time:** The precise UTC timestamp.
- **Action:** The API operation executed (e.g. `ec2:TerminateInstances`, `iam:CreateUser`).
- **Source IP & User Agent:** The client IP address and software used.
- **Parameters & Response:** Request parameters and whether the call succeeded or failed with `AccessDenied`.

**CloudWatch vs CloudTrail:**
A simple heuristic: **CloudWatch monitors performance and health** (metrics, alarms, app logs). **CloudTrail audits API actions and governance** (who called what API).

## See it
| Feature | AWS CloudTrail | Amazon CloudWatch |
|---|---|---|
| Primary Focus | Auditing, governance, and compliance | Performance monitoring, logs, and telemetry |
| Core Question | *"Who called what API at what time?"* | *"How is the application performing right now?"* |
| Event Types | Management events, Data events | Metrics (CPU, IOPS), Alarms, Application logs |
| Default History | 90-day Event History enabled free | Varies by log group retention setting |

```bash
# Query recent CloudTrail events to identify who stopped an EC2 instance
aws cloudtrail lookup-events \
  --lookup-attributes AttributeKey=EventName,AttributeValue=StopInstances \
  --query "Events[*].[EventTime,Username,Resources[0].ResourceName]" \
  --output table
```

## Go deeper
By default, CloudTrail provides 90 days of Event History free. To retain audit logs for multi-year compliance, create a **Multi-Region Trail** that writes encrypted logs to an Amazon S3 bucket with **Log File Integrity Validation** enabled. This uses SHA-256 cryptographic hashing to prove to auditors that log files were not modified or tampered with.

Modern Infrastructure as Code pipelines enforce Automated Policy as Code using tools like AWS CloudFormation Guard and Open Policy Agent (OPA). By scanning templates during continuous integration builds before deployment, security teams automatically prevent insecure configurations—such as unencrypted EBS volumes or public S3 buckets—from ever reaching cloud environments.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Relying on the 90-day free event history for compliance; historical events are permanently purged on day 91 unless a trail writes to S3.
- Data events (e.g. s3:GetObject or lambda:Invoke) are not recorded by default due to high volume; you must explicitly enable them.

## Remember
- CloudTrail records an audit history of all API calls made via the Console, CLI, and SDKs.
- CloudTrail answers "Who called what API, from where, and when?"
- Production accounts should enable a Multi-Region Trail delivering encrypted logs to a secure S3 bucket.
