---
slug: verifying-against-the-six-pillars
title: "Verifying Architecture Against the Six Pillars"
topic: production-architecture
kind: technique
summary: "Audit the production capstone against all six pillars of the AWS Well-Architected Framework."
tags: ['well-architected-review', 'audit', 'compliance', 'six-pillars']
related: ['the-six-pillars-of-architecture', 'three-tier-web-architecture', 'tracing-an-end-to-end-request']
---

> **In one line:** Validate production readiness by auditing architecture against all six Well-Architected pillars.

## The idea
Before deploying an application to production, conducting a structured Well-Architected audit ensures compliance with cloud best practices across all six pillars:

1. **Operational Excellence Audit:**
   - Is all infrastructure defined declaratively using CloudFormation, CDK, or Terraform?
   - Are application and access logs centralized in CloudWatch Logs with explicit retention periods?
   - Are operational runbooks defined for incident response?
2. **Security Audit:**
   - Is the root user locked with MFA and stripped of access keys?
   - Do compute instances use IAM roles with least-privilege permissions instead of static credentials?
   - Are S3 Block Public Access and default SSE-S3 encryption enabled on all storage buckets?
   - Are databases isolated in private subnets with chained security groups?
3. **Reliability Audit:**
   - Does every tier span at least two, and ideally three, independent Availability Zones?
   - Does the relational database utilize Multi-AZ automated failover?
   - Are automated point-in-time recovery and snapshot lifecycle policies active?
4. **Performance Efficiency Audit:**
   - Are static assets cached globally at edge locations using Amazon CloudFront?
   - Have compute workloads been evaluated for AWS Graviton ARM processor adoption?
5. **Cost Optimization Audit:**
   - Are steady-state workloads covered by Compute Savings Plans?
   - Are S3 Lifecycle rules configured to tier aging data into Intelligent-Tiering and Glacier?
   - Are CloudWatch billing alarms and AWS Budgets active?
6. **Sustainability Audit:**
   - Are compute instances rightsized to maximize utilization?
   - Are serverless architectures leveraged to eliminate idle resource consumption?

## See it
| Well-Architected Pillar | Capstone Implementation Component | Verification Standard |
|---|---|---|
| **Operational Excellence** | CloudFormation templates + CloudWatch Logs Insights | 100% of infrastructure as code; zero manual console drift |
| **Security** | Private subnets, IAM Roles, AWS WAF, KMS SSE | No public databases; zero hardcoded secrets; TLS enforced |
| **Reliability** | Multi-AZ ALB + Multi-AZ Aurora + Auto Scaling | Survives complete AZ failure with zero manual intervention |
| **Performance Efficiency** | CloudFront CDN + Graviton3 t4g instances | Sub-10ms global edge delivery; ARM price-performance |
| **Cost Optimization** | Compute Savings Plans + S3 Lifecycle rules | Right-sized instances; automated tiering to Glacier |
| **Sustainability** | Fargate serverless containers + S3 expiration | Zero idle server energy consumption; automatic data cleanup |

```bash
# Generate a formal Well-Architected milestone report via CLI
aws wellarchitected create-milestone \
  --workload-id 1234567890abcdef1234567890abcdef \
  --milestone-name "Production-Go-Live-v1"
```

## Go deeper
Achieving Well-Architected validation is an ongoing operational commitment. High-performing engineering organizations integrate automated security and cost linters (such as cfn-lint, checkov, and Infracost) into their continuous deployment pipelines to catch Well-Architected regressions before pull requests merge.

Continuous architectural health is evaluated using the AWS Well-Architected Tool directly in the management console. Organizations perform periodic milestones reviews against official AWS lens standards (such as the Serverless Lens, SaaS Lens, or Financial Services Lens), surfacing high-risk issues and generating actionable remediation plans to align with cloud-native best practices.

## Watch out
- Treating the Well-Architected audit as a superficial checkbox; unresolved High-Risk Issues represent active operational vulnerabilities.
- Over-focusing on cost while neglecting automated backup restore testing and disaster recovery drills.

## Remember
- A Well-Architected audit systematically evaluates all six architectural pillars prior to production go-live.
- Production verification requires infrastructure as code, multi-AZ resilience, and least-privilege security.
- Well-Architected reviews must be repeated periodically as applications and cloud technologies evolve.
