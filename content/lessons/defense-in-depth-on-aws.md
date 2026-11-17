---
slug: defense-in-depth-on-aws
title: "Defense in Depth on AWS"
topic: production-architecture
kind: pattern
summary: "Layer security controls across edge, identity, network, compute, and storage to prevent single breaches."
tags: ['defense-in-depth', 'security', 'layers', 'architecture']
related: ['aws-kms-and-envelope-encryption', 'security-groups-vs-nacls', 'security-services-guardduty-waf-shield']
---

> **In one line:** Defense in depth implements multiple independent layers of security across the entire cloud stack.

## The idea
Security in the cloud must never rely on a single defensive perimeter. **Defense in Depth** is an information security strategy where multiple independent defensive mechanisms are layered throughout an IT infrastructure. If an attacker breaches or bypasses one layer, subsequent layers prevent unauthorized access to customer data.

The Five Core Security Layers on AWS:
1. **Edge / Perimeter Layer:** AWS Shield protects against DDoS attacks; AWS WAF inspects HTTP payloads for SQL injection and cross-site scripting (XSS); Amazon CloudFront terminates TLS sessions globally.
2. **Identity & Access Management (IAM) Layer:** Enforces strict least privilege, mandatory multi-factor authentication (MFA), short-lived temporary STS credentials, and Service Control Policies (SCPs).
3. **Network Layer:** Amazon VPC isolates resources inside private subnets; stateful Security Groups filter instance traffic; stateless Network ACLs protect subnet boundaries.
4. **Compute Layer:** Hardened AMIs, automated OS patch baselines via Systems Manager, instance profiles with zero hardcoded keys, and vulnerability scanning with Amazon Inspector.
5. **Data Storage Layer:** Encryption at rest with AWS KMS, encryption in transit via TLS, S3 Block Public Access, and immutable backups protected by Object Lock.

## See it
| Security Layer | AWS Protective Controls | What It Defends Against |
|---|---|---|
| Edge / Perimeter | AWS Shield, AWS WAF, Route 53 | DDoS attacks, SQL injection, bot scrapers |
| Identity (IAM) | Least-privilege policies, MFA, IAM Roles | Credential theft, unauthorized privilege escalation |
| Network | VPC private subnets, Security Groups, NACLs | Unauthorized network access, port scanning |
| Compute | Systems Manager Patch Manager, Inspector | Unpatched OS vulnerabilities, remote code execution |
| Data | AWS KMS, S3 Object Lock, TLS encryption | Data exfiltration, accidental deletion, ransomware |

```bash
# Audit account-wide security baselines using AWS Security Hub
aws securityhub get-enabled-standards
```

## Go deeper
AWS Security Hub acts as a centralized cloud security posture management (CSPM) service. It automatically aggregates security findings from Amazon GuardDuty, Amazon Inspector, and AWS Macie, scoring your compliance against the CIS AWS Foundations Benchmark.

Continuous architectural health is evaluated using the AWS Well-Architected Tool directly in the management console. Organizations perform periodic milestones reviews against official AWS lens standards (such as the Serverless Lens, SaaS Lens, or Financial Services Lens), surfacing high-risk issues and generating actionable remediation plans to align with cloud-native best practices.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Assuming that a strong network firewall makes data encryption unnecessary; assume the perimeter can be breached.
- Treating security as a post-launch phase; integrate automated security linting directly into CI/CD pipelines.

## Remember
- Defense in Depth implements multiple overlapping security controls across five distinct architectural layers.
- A breach at the perimeter layer must be stopped by network isolation, IAM policies, and data encryption.
- AWS Security Hub centralizes compliance findings against industry benchmarks like CIS AWS Foundations.
