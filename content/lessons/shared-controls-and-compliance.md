---
slug: shared-controls-and-compliance
title: "Shared Controls and Compliance"
topic: security-and-iam
kind: concept
summary: "Examine inherited controls, shared controls like patch management, and customer-specific controls."
tags: ['controls', 'compliance', 'patch-management', 'security']
related: ['shared-responsibility-model', 'shared-responsibility-by-service', 'defense-in-depth-on-aws']
---

> **In one line:** Security controls are categorized into inherited physical controls, shared operational controls, and customer-specific configurations.

## The idea
When preparing for regulatory compliance audits (such as SOC 2, HIPAA, or ISO 27001), organizations classify internal security controls into three distinct categories based on their relationship with AWS:

- **Inherited Controls:** Controls that a customer fully inherits from AWS. You do not need to build, manage, or prove these controls yourself; you simply present AWS's third-party audit reports to your auditors. Examples include physical data center access security, environmental climate controls, and hardware decommissioning procedures.
- **Shared Controls:** Controls that apply to both the infrastructure layer (AWS) and the customer layer (you). Both parties must implement separate, corresponding controls:
  - **Patch Management:** AWS patches the virtualization hypervisor, network switches, and managed service platforms. The customer patches guest operating systems on EC2 and application dependencies.
  - **Configuration Management:** AWS maintains configurations of its underlying infrastructure devices. The customer configures their own AWS resources, VPCs, and database settings.
  - **Awareness & Training:** AWS trains its employees; customers must train their own staff.
- **Customer-Specific Controls:** Controls solely implemented and governed by the customer. Examples include customer data classification, network zone segregation inside VPCs, employee access termination, and application business logic.

## See it
| Control Class | Responsibility Split | Example Implementations |
|---|---|---|
| Inherited Controls | 100% AWS | Biometric data center security, redundant diesel generators |
| Shared: Patching | AWS (hypervisors) + Customer (EC2) | AWS patches Xen/Nitro; Customer runs `yum update` or Patch Manager |
| Shared: Config | AWS (underlying fabric) + Customer (VPC/IAM) | AWS configures cloud API; Customer configures Security Groups |
| Customer-Specific | 100% Customer | Data classification policies, least privilege IAM policies |

```bash
# Automate customer patch management across EC2 instances using AWS Systems Manager
aws ssm create-patch-baseline \
  --name "Production-Linux-Baseline" \
  --operating-system AMAZON_LINUX_2023 \
  --approval-rules "PatchRules=[{PatchFilterGroup={PatchFilters=[{Key=SECURITY,Values=[CRITICAL,IMPORTANT]}]},ApproveAfterDays=7}]"
```

## Go deeper
AWS Systems Manager Patch Manager allows organizations to automate customer-side shared patch management across thousands of EC2 instances. You define patch baselines, test schedules in staging environments, and enforce automated maintenance windows without logging into individual virtual machines.

In enterprise production environments, organizations implement Permission Boundaries alongside Service Control Policies (SCPs) to set the maximum permissions that identity administrators can delegate. This ensures that even privileged developers cannot escalate their own permissions or bypass mandatory security controls, establishing an immutable baseline of administrative guardrails.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Assuming third-party compliance certificates (like AWS PCI-DSS) automatically make your hosted application compliant.
- Treating shared controls as exclusively AWS responsibilities during regulatory compliance audits.

## Remember
- Inherited controls (physical security, hardware) are fully provided by AWS.
- Shared controls (patching, configuration management) require action from both AWS and the customer.
- Customer-specific controls (data access, encryption policies) are managed entirely by your team.
