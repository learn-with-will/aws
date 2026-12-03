---
slug: threat-detection-and-protection
title: "Threat detection and protection"
topic: security
kind: concept
summary: "The services that watch the café for threats (GuardDuty, Inspector, Macie, Detective, Security Hub) and the ones that block attacks (AWS WAF, Shield)."
goal: "Say what GuardDuty, Inspector, Macie, Detective and Security Hub each find, put AWS WAF rules in front of the ALB, and compare Shield tiers."
requires: [defense-in-depth, amazon-cloudfront]
api: ["aws guardduty create-detector", "aws wafv2 create-web-acl", "aws wafv2 associate-web-acl"]
aliases: [security-services-guardduty-waf-shield]
tags: [security, guardduty, security-hub, waf, shield]
related: [defense-in-depth, encryption-and-aws-kms, amazon-cloudfront, aws-cloudtrail]
---
## Why you need it

> **Key idea:** some services **find** problems and report them; others **block** attacks before they reach the café.

The café's layers (lesson 21.1) make attacks harder, but nobody can watch CloudTrail logs and
network traffic all day. AWS has managed services for that: some **detect** threats, weaknesses and
exposed data and report them as **findings**; others **protect** the café by filtering web requests
and absorbing floods of traffic. This lesson puts each one in its place.

## Services that find problems

> **Key idea:** **GuardDuty** finds threats, **Inspector** vulnerabilities, **Macie** sensitive data; **Detective** investigates; **Security Hub** brings it together.

| Service | The question it answers |
|---|---|
| Amazon GuardDuty | Is something attacking us, or already in? |
| Amazon Inspector | Which software has known vulnerabilities? |
| Amazon Macie | Where is sensitive data, and is it exposed? |
| Amazon Detective | What happened, and how far did it go? |
| AWS Security Hub | What matters most, across all of these? |

- **Amazon GuardDuty** analyzes CloudTrail management events, VPC Flow Logs and DNS query logs, and
  can add protection plans such as malware scanning and runtime monitoring. It uses threat
  intelligence, such as lists of malicious addresses, and machine learning to find things like
  stolen credentials in use, an instance mining cryptocurrency, or an instance talking to a known
  malicious server. It reads independent copies of those sources: you don't need to set up VPC
  Flow Logs for it.
- **Amazon Inspector** scans EC2 instances, container images in Amazon ECR and Lambda functions for
  software vulnerabilities and unintended network exposure, continually.
- **Amazon Macie** keeps an inventory of S3 buckets, flags ones that become publicly accessible, and
  discovers sensitive data such as personal information in objects.
- **Amazon Detective** collects log data and links it to GuardDuty findings, with up to a year of
  history, so you can see what a suspicious role or address did before and after.
- **AWS Security Hub** gathers and **correlates** the findings from GuardDuty, Inspector, Macie and
  **Security Hub CSPM**, and ranks them by risk. Security Hub CSPM (cloud security posture
  management) is the original Security Hub under a new name; the new Security Hub became generally
  available in December 2025. CSPM checks your account's settings against standards such as AWS Foundational
  Security Best Practices, CIS and PCI DSS.

> **You might think:** "GuardDuty will stop an attack."
>
> **Actually:** GuardDuty **detects** and reports. Stopping is up to you: an alarm, a person, or an
> automated response through EventBridge (lesson 16.4) that, for example, isolates an instance.

For the café, the sensible start is **GuardDuty** in its Region and **Security Hub** on top. When
you enable GuardDuty in a Region for the first time, a free trial covers its foundational sources:

```bash
export AWS_REGION=eu-west-1
DET=$(aws guardduty create-detector --enable \
  --tags Project=cafe --query DetectorId --output text)
aws guardduty create-sample-findings --detector-id "$DET"
aws guardduty list-findings --detector-id "$DET" --max-items 5
```

`create-sample-findings` adds example findings marked as samples, so you can see what they look
like. `aws guardduty delete-detector --detector-id "$DET"` turns GuardDuty off again.

## AWS WAF

> **Key idea:** a **web ACL** checks every HTTP request against **rules** before it reaches CloudFront's or the ALB's origin.

**AWS WAF** is a web application firewall. You create a **web ACL** (the new console calls it a
**protection pack**) with **rules** and a **default action**, then attach it to a resource such as
a CloudFront distribution, an Application Load Balancer or an API Gateway API. Rules can match the
source address or country, strings and patterns in a request, request sizes, SQL injection and
cross-site scripting attempts.

Two kinds of rules cover most of what the café needs:

- **Managed rule groups**, maintained by AWS or sellers in AWS Marketplace. AWS's **core rule set**
  (`AWSManagedRulesCommonRuleSet`) protects against a wide range of common web exploits.
- **Rate-based rules** count requests per source address over a window, 5 minutes by default, and
  block addresses above a limit (at least 10). That stops one client from hammering the order form.

```json
// waf-rules.json
[
  { "Name": "common-attacks", "Priority": 0,
    "Statement": { "ManagedRuleGroupStatement":
      { "VendorName": "AWS", "Name": "AWSManagedRulesCommonRuleSet" } },
    "OverrideAction": { "None": {} },
    "VisibilityConfig": { "SampledRequestsEnabled": true,
      "CloudWatchMetricsEnabled": true, "MetricName": "common-attacks" } },
  { "Name": "too-many-requests", "Priority": 1,
    "Statement": { "RateBasedStatement":
      { "Limit": 500, "EvaluationWindowSec": 300, "AggregateKeyType": "IP" } },
    "Action": { "Block": {} },
    "VisibilityConfig": { "SampledRequestsEnabled": true,
      "CloudWatchMetricsEnabled": true, "MetricName": "too-many-requests" } }
]
```

A web ACL for an ALB has the `REGIONAL` scope and lives in the ALB's Region. One for CloudFront has
the `CLOUDFRONT` scope and must be created in `us-east-1`. With the ALB's ARN in `$ALB` (lesson
7.2):

```bash
ACL=$(aws wafv2 create-web-acl --name cafe-waf --scope REGIONAL \
  --default-action Allow={} --rules file://waf-rules.json \
  --visibility-config SampledRequestsEnabled=true,CloudWatchMetricsEnabled=true,MetricName=cafe-waf \
  --tags Key=Project,Value=cafe --query Summary.ARN --output text)
aws wafv2 associate-web-acl --web-acl-arn "$ACL" --resource-arn "$ALB"
```

A web ACL and its rules are charged per month, plus per million requests inspected.

## AWS Shield

> **Key idea:** **Shield Standard** protects every customer from common network floods at no extra charge; **Shield Advanced** adds more, for a subscription.

A **DDoS attack** (distributed denial of service) floods a site with traffic from many machines so
real customers can't get through. AWS's protections come in two tiers:

- **AWS Shield Standard** is automatic for all AWS customers, at no additional charge. It defends
  against the most common network and transport layer attacks, such as SYN floods and UDP
  reflection. Resources at the edge, such as CloudFront distributions and Route 53 hosted zones,
  benefit most, which is one more reason to put CloudFront in front.
- **AWS Shield Advanced** is a paid subscription for EC2 instances, load balancers, CloudFront,
  Route 53 and Global Accelerator. It adds automatic application layer mitigation, detailed attack
  visibility and help from the **Shield Response Team**, and it covers the standard AWS WAF fees
  for the resources it protects.

The café needs Shield Standard, which it already has, and AWS WAF on CloudFront. Shield Advanced
is for businesses whose sites are frequent targets or must stay up under attack.

## Common mistakes

- **Turning on GuardDuty and never reading it.** Send high-severity findings to an alarm or a person.
- **WAF on the ALB only, behind CloudFront.** Put it where requests arrive first: on CloudFront.
- **A CloudFront web ACL outside `us-east-1`.** The `CLOUDFRONT` scope only works there.
- **Expecting WAF to understand the café.** Managed rules block common attacks, not business abuse.

## Recap

- GuardDuty detects threats, Inspector finds vulnerabilities, Macie finds sensitive data, and
  Detective helps investigate.
- Security Hub correlates their findings with Security Hub CSPM's posture checks.
- AWS WAF filters HTTP requests with managed rule groups and rate-based rules on CloudFront, an
  ALB or other resources.
- Shield Standard protects everyone from common network floods; Shield Advanced is a paid
  subscription with more protection and expert help.

**You now know which AWS services watch and shield the café.** Next, chapter 22 steps back to the
whole business: lesson 22.1 introduces AWS Organizations.
