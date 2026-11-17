---
slug: security-services-guardduty-waf-shield
title: "GuardDuty, AWS WAF, and Shield"
topic: production-architecture
kind: tool
summary: "Detect threats with GuardDuty, filter Layer 7 traffic with AWS WAF, and mitigate DDoS with AWS Shield."
tags: ['guardduty', 'waf', 'shield', 'threat-detection']
related: ['defense-in-depth-on-aws', 'cloudfront-security-and-certificates', 'cloudwatch-alarms-and-notifications']
---

> **In one line:** Protect cloud systems using Shield for DDoS, WAF for Layer 7 web attacks, and GuardDuty for threat detection.

## The idea
AWS provides a trio of specialized security services operating across perimeter defense and automated threat detection:

1. **AWS Shield (DDoS Protection):**
   - **Shield Standard:** Enabled **automatically for all AWS customers at zero charge**. Defends against common Layer 3 and Layer 4 Distributed Denial of Service (DDoS) attacks (e.g. SYN floods, UDP reflection).
   - **Shield Advanced:** Paid enterprise subscription offering dedicated 24/7 DDoS Response Team (DRT) support, financial cost protection against scaling spikes during an attack, and advanced mitigation for CloudFront, Route 53, and ALBs.
2. **AWS WAF (Web Application Firewall - Layer 7):**
   - Monitors HTTP and HTTPS requests forwarded to Amazon CloudFront, Application Load Balancers, or Amazon API Gateway.
   - Blocks application-layer exploits: SQL Injection (SQLi), Cross-Site Scripting (XSS), rate-limiting abusive IP addresses, and blocking geographic regions.
   - Provides AWS Managed Rulesets (e.g. Core Rule Set, Known Bad Inputs) maintained by AWS security teams.
3. **Amazon GuardDuty (Intelligent Threat Detection):**
   - An agentless threat detection service that continuously monitors VPC Flow Logs, CloudTrail management and data events, DNS query logs, and EKS audit logs.
   - Uses machine learning and threat intelligence feeds to identify compromised EC2 instances, unauthorized cryptocurrency mining, and compromised IAM credentials.

## See it
| Service | Layer / Scope | Detection vs Prevention | Input Sources |
|---|---|---|---|
| AWS Shield | Layer 3 & 4 (Network/Transport) | Inline automated DDoS mitigation | Global network edge telemetry |
| AWS WAF | Layer 7 (Application HTTP/HTTPS) | Inline prevention (Block / Allow / Count) | Inbound web requests to ALB/CloudFront |
| Amazon GuardDuty | Account & Resource Behavior | Asynchronous detection & alerting | CloudTrail, VPC Flow Logs, DNS logs |

```bash
# Enable Amazon GuardDuty threat detection in your current Region
aws guardduty create-detector --enable

# List current high-severity threat findings detected by GuardDuty
aws guardduty list-findings --detector-id 1234567890abcdef1234567890abcdef
```

## Go deeper
GuardDuty operates completely out-of-band and does not require installing an agent on instances. It analyzes AWS foundation logs without impacting network throughput or instance CPU. When a high-severity finding occurs, GuardDuty dispatches an EventBridge event that can trigger automated Lambda remediation (e.g. isolating an instance).

Continuous architectural health is evaluated using the AWS Well-Architected Tool directly in the management console. Organizations perform periodic milestones reviews against official AWS lens standards (such as the Serverless Lens, SaaS Lens, or Financial Services Lens), surfacing high-risk issues and generating actionable remediation plans to align with cloud-native best practices.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Assuming AWS WAF protects against network layer SYN floods; network DDoS is mitigated by AWS Shield.
- Failing to review and remediate GuardDuty alerts; untreated findings indicate active compromise in your cloud environment.

## Remember
- AWS Shield Standard provides automatic, free Layer 3 and 4 DDoS defense.
- AWS WAF blocks Layer 7 application vulnerabilities like SQL injection and XSS.
- Amazon GuardDuty uses machine learning on account telemetry to detect active security compromises.
