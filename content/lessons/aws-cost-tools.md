---
slug: aws-cost-tools
title: "AWS Cost Explorer and Pricing Tools"
topic: production-architecture
kind: tool
summary: "Analyze historical spend with Cost Explorer, forecast usage, and simulate designs with the Pricing Calculator."
tags: ['cost-explorer', 'pricing-calculator', 'forecasting', 'budgets']
related: ['aws-pricing-fundamentals', 'cost-optimization-levers', 'aws-budgets-and-billing-alarms']
---

> **In one line:** AWS provides Cost Explorer, the Pricing Calculator, and Budgets to analyze, forecast, and control cloud spending.

## The idea
AWS provides dedicated tools to help organizations plan, monitor, and analyze infrastructure costs throughout the cloud adoption lifecycle:

- **AWS Pricing Calculator (<https://calculator.aws>):**
  - A free web-based modeling tool used *before* launching resources.
  - Allows architects to simulate infrastructure designs, estimate monthly service costs, compare On-Demand versus Savings Plans, and export detailed cost breakdowns for business stakeholders.
- **AWS Cost Explorer:**
  - A visual analytics tool used to analyze and visualize historical spending *after* launching resources.
  - Generates custom charts and reports broken down by Service, Region, Account, Usage Type, and Cost Allocation Tags.
  - Includes predictive machine learning forecasting to project your end-of-month bill based on current usage trends.
- **Cost Allocation Tags:**
  - Metadata key-value pairs (e.g. `CostCenter=FinTech`, `Environment=Production`, `Project=MobileApp`) attached to resources.
  - Enabling cost allocation tags in the billing console allows Cost Explorer to generate departmental chargeback reports showing exactly how much each team spends.

## See it
```bash
# Query monthly historical cost broken down by service using the Cost Explorer CLI
aws ce get-cost-and-usage \
  --time-period Start=2026-08-01,End=2026-08-25 \
  --granularity MONTHLY \
  --metrics "UnblendedCost" \
  --group-by Type=DIMENSION,Key=SERVICE \
  --query "ResultsByTime[*].Groups[*].[Keys[0],Metrics.UnblendedCost.Amount]" \
  --output table
```

| Tool | When to Use | Primary Function | Output |
|---|---|---|---|
| Pricing Calculator | Pre-deployment | Estimate and model proposed architectural costs | Shareable architectural estimate URL |
| Cost Explorer | Post-deployment | Visualize historical spending, filter by tags, forecast | Interactive visual charts and CSV exports |
| AWS Budgets | Ongoing operational | Set spending thresholds and configure alert notifications | SNS emails, Slack alerts, auto-actions |
| Cost Anomaly Detection | Continuous background | ML detection of unexpected cost spikes | Anomaly alerts with root-cause service analysis |

## Go deeper
AWS Cost Categories allows multi-account organizations to group complex billing line items into meaningful business categories (e.g. combining shared networking, security, and developer accounts under an "Infrastructure Shared Services" cost category) for clear financial reporting.

Continuous architectural health is evaluated using the AWS Well-Architected Tool directly in the management console. Organizations perform periodic milestones reviews against official AWS lens standards (such as the Serverless Lens, SaaS Lens, or Financial Services Lens), surfacing high-risk issues and generating actionable remediation plans to align with cloud-native best practices.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Cost Allocation Tags are not retroactive; activating a tag today tracks costs forward from today, but cannot tag historical past spending.
- Cost Explorer data refreshes up to three times a day; it is not a real-time per-second telemetry tool.

## Remember
- The AWS Pricing Calculator models proposed infrastructure costs prior to deployment.
- AWS Cost Explorer provides historical spending analysis, filtering by cost tags, and forecasting.
- Cost Allocation Tags allow organizations to implement departmental chargeback and showback reporting.
