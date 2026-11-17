---
slug: well-architected-framework-overview
title: "The AWS Well-Architected Framework"
topic: production-architecture
kind: concept
summary: "Evaluate cloud architectures against proven standards using the official AWS Well-Architected tool and review."
tags: ['well-architected', 'framework', 'best-practices', 'governance']
related: ['the-six-pillars-of-architecture', 'architectural-trade-offs', 'three-tier-web-architecture']
---

> **In one line:** The Well-Architected Framework provides consistent best practices to design reliable, secure, and cost-efficient cloud systems.

## The idea
The **AWS Well-Architected Framework** helps cloud architects build secure, high-performing, resilient, and efficient infrastructure for their applications. Developed from decades of reviewing thousands of customer architectures, the framework provides a consistent approach to evaluate architectures and implement scalable designs.

Core components of the Framework:
- **Six Pillars:** The foundational categories of architectural health: Operational Excellence, Security, Reliability, Performance Efficiency, Cost Optimization, and Sustainability.
- **Design Principles:** Strategic principles that guide architectural decisions (e.g. "Stop guessing your capacity needs", "Automate security best practices", "Test systems at production scale").
- **Well-Architected Tool:** A free tool available directly in the AWS Console that guides teams through structured questionnaires, evaluates workloads against framework questions, highlights High-Risk Issues (HRIs), and generates remediation milestone reports.
- **Lenses:** Extends the framework to specific industry domains, such as the Serverless Lens, SaaS Lens, Machine Learning Lens, and Financial Services Lens.

## See it
| Strategic Design Principle | What It Means in Practice |
|---|---|
| Stop guessing capacity needs | Use auto-scaling and serverless to match capacity directly to demand |
| Test systems at production scale | Provision test environments on demand, run tests, and decommission |
| Automate architectural experimentation | Use Infrastructure as Code (CloudFormation) to automate testing |
| Allow for evolutionary architectures | Design loosely coupled microservices that evolve independently |
| Drive architectures using data | Collect telemetry metrics in CloudWatch to make data-driven decisions |
| Improve through game days | Simulate production disaster events regularly to test team readiness |

```bash
# Create a Well-Architected Workload review in the AWS Management Console
aws wellarchitected create-workload \
  --workload-name "ProductionEcommercePlatform" \
  --description "Core shopping cart and checkout architecture" \
  --environment PRODUCTION \
  --review-owner "LeadArchitect" \
  --lenses "wellarchitected"
```

## Go deeper
The Well-Architected Framework is not an audit or a pass/fail compliance test; it is an iterative engineering process. Teams conduct Well-Architected Reviews before launching major workloads and repeat them periodically to measure progress as systems evolve and cloud technologies advance.

Continuous architectural health is evaluated using the AWS Well-Architected Tool directly in the management console. Organizations perform periodic milestones reviews against official AWS lens standards (such as the Serverless Lens, SaaS Lens, or Financial Services Lens), surfacing high-risk issues and generating actionable remediation plans to align with cloud-native best practices.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Treating a Well-Architected Review as a one-time exercise; cloud architectures must evolve continuously.
- Ignoring High-Risk Issues (HRIs) identified by the Well-Architected Tool before deploying to production.

## Remember
- The Well-Architected Framework guides architects using proven design principles and questions.
- The framework is organized into six pillars of architectural health.
- The AWS Well-Architected Tool automates reviews and tracks remediation milestones directly in the console.
