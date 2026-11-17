---
slug: the-six-pillars-of-architecture
title: "The Six Well-Architected Pillars"
topic: production-architecture
kind: concept
summary: "Explore Operational Excellence, Security, Reliability, Performance Efficiency, Cost, and Sustainability."
tags: ['six-pillars', 'sustainability', 'reliability', 'excellence']
related: ['well-architected-framework-overview', 'architectural-trade-offs', 'verifying-against-the-six-pillars']
---

> **In one line:** The six Well-Architected pillars cover Operations, Security, Reliability, Performance, Cost, and Sustainability.

## The idea
The AWS Well-Architected Framework is structured across **six pillars**. Every architecture must balance all six to be viable:

1. **Operational Excellence:** The ability to support development and run workloads effectively, gain insight into their operations, and continuously improve processes. Focus areas: perform operations as code (IaC), make frequent small reversible changes, anticipate failure, and learn from operational incidents.
2. **Security:** Protecting data, systems, and assets to take advantage of cloud technologies to improve security posture. Focus areas: strong identity foundation (IAM), traceability (CloudTrail/CloudWatch), security at all layers (defense in depth), automated protection, and protecting data in transit and at rest.
3. **Reliability:** The ability of a workload to perform its intended function correctly and consistently when expected. Focus areas: automatically recover from failure, test recovery procedures, scale horizontally, and stop guessing capacity.
4. **Performance Efficiency:** The ability to use computing resources efficiently to meet system requirements and maintain efficiency as demand changes. Focus areas: democratize advanced technologies, go global in minutes, use serverless architectures, and experiment frequently.
5. **Cost Optimization:** The ability to run systems to deliver business value at the lowest price point. Focus areas: implement cloud financial management, adopt consumption models, measure overall efficiency, and stop spending money on data center operations.
6. **Sustainability (Added in 2021):** Minimizing the environmental impacts of running cloud workloads. Focus areas: understand your impact, establish sustainability goals, maximize utilization, anticipate new hardware, and use managed services.

## See it
| Well-Architected Pillar | Core Focus | Example AWS Services |
|---|---|---|
| **Operational Excellence** | Automate ops, continuous improvement | CloudFormation, CloudWatch, Systems Manager |
| **Security** | Confidentiality, integrity, privilege | IAM, KMS, AWS WAF, GuardDuty, Security Hub |
| **Reliability** | Fault tolerance, automated recovery | Multi-AZ RDS, Auto Scaling, Route 53, SQS |
| **Performance Efficiency** | Compute sizing, low latency, caching | CloudFront, ElastiCache, Graviton, Lambda |
| **Cost Optimization** | Financial management, eliminate waste | Cost Explorer, Budgets, Spot Instances, Compute Savings Plans |
| **Sustainability** | Environmental impact, energy efficiency | Graviton ARM instances, Serverless, S3 Lifecycle |

```bash
# Review high-risk issues across pillars in an active workload review
aws wellarchitected get-workload \
  --workload-id 1234567890abcdef1234567890abcdef \
  --query "Workload.RiskCounts"
```

## Go deeper
The Sustainability pillar addresses the environmental footprint of digital technology. By migrating workloads to AWS Graviton processors (which use up to 60% less energy for the same performance) and utilizing serverless architectures that consume zero energy when idle, organizations directly reduce carbon emissions.

Continuous architectural health is evaluated using the AWS Well-Architected Tool directly in the management console. Organizations perform periodic milestones reviews against official AWS lens standards (such as the Serverless Lens, SaaS Lens, or Financial Services Lens), surfacing high-risk issues and generating actionable remediation plans to align with cloud-native best practices.

## Watch out
- Assuming the Well-Architected Framework has only five pillars; Sustainability was officially added in 2021.
- Sacrificing Security or Reliability completely to achieve extreme Cost Optimization; balance is required.

## Remember
- The Well-Architected Framework consists of exactly six pillars.
- Sustainability was introduced in 2021 to address the environmental footprint of cloud workloads.
- Operational Excellence emphasizes performing operations as code and anticipating failure.
