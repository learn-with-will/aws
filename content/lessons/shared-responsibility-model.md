---
slug: shared-responsibility-model
title: "The Shared Responsibility Model"
topic: security-and-iam
kind: concept
summary: "Differentiate AWS responsibility for security OF the cloud from customer responsibility IN the cloud."
tags: ['shared-responsibility', 'security', 'compliance', 'governance']
related: ['shared-responsibility-by-service', 'shared-controls-and-compliance', 'iam-identities']
---

> **In one line:** AWS is responsible for security OF the cloud, while the customer is responsible for security IN the cloud.

## The idea
Security and compliance at AWS are a shared partnership between AWS and the customer, formally defined as the **Shared Responsibility Model**. Understanding where AWS's responsibility ends and your responsibility begins is the most critical security concept in cloud computing.

The model is divided into two clear domains:
- **Security OF the Cloud (AWS Responsibility):** AWS protects the global infrastructure that runs all the services offered in the AWS Cloud. This includes physical data center security (biometric access, guards, video surveillance), environmental controls (generators, HVAC, fire suppression), hardware maintenance, disk destruction, physical cabling, and the virtualization hypervisor layer.
- **Security IN the Cloud (Customer Responsibility):** The customer is solely responsible for what they configure and store in AWS. This includes customer data classification, network firewall configuration (Security Groups and NACLs), identity and access management (IAM users, credentials, password policies), operating system patching on virtual servers, application code vulnerabilities, and data encryption both at rest and in transit.

Never assume "AWS secures everything." If you leave an S3 bucket publicly readable, grant overly permissive IAM roles, or fail to patch known vulnerabilities on an EC2 instance, AWS cannot and will not protect you.

## See it
| Responsibility Layer | AWS Responsibility (Security OF the Cloud) | Customer Responsibility (Security IN the Cloud) |
|---|---|---|
| Physical Facilities | Data center security, power, climate, physical access | None (customers cannot enter facilities) |
| Hardware & Hypervisor | Server hardware, routers, virtualization hypervisor | None |
| Network Infrastructure | Global fiber, physical switches, perimeter firewalls | Virtual Private Cloud (VPC), subnets, routing |
| Firewall Configuration | Underlying network fabric protection | Security Groups, Network ACLs, AWS WAF rules |
| Operating System | Managed services runtimes (Lambda, S3) | Guest OS on EC2 (Linux/Windows patches) |
| Customer Data | Infrastructure encryption primitives (KMS) | Data encryption at rest/transit, backup schedules |
| Identity & Access | IAM service availability and API integrity | Creating users, enforcing MFA, defining IAM policies |

```bash
# Customer responsibility in action: configure an EC2 security group to restrict inbound SSH
aws ec2 authorize-security-group-ingress \
  --group-id sg-0123456789abcdef0 \
  --protocol tcp \
  --port 22 \
  --cidr 203.0.113.50/32

# Verify customer-defined firewall rules
aws ec2 describe-security-groups --group-ids sg-0123456789abcdef0
```

## Go deeper
Third-party auditors independently verify AWS's compliance with global security standards, including SOC 1/2/3, ISO 27001, PCI DSS Level 1, and FedRAMP. Customers can download official AWS compliance audit reports on demand via the AWS Artifact console service to satisfy their own regulatory audits.

In enterprise production environments, organizations implement Permission Boundaries alongside Service Control Policies (SCPs) to set the maximum permissions that identity administrators can delegate. This ensures that even privileged developers cannot escalate their own permissions or bypass mandatory security controls, establishing an immutable baseline of administrative guardrails.

## Watch out
- Assuming AWS automatically encrypts data or restricts network traffic; customers must explicitly configure access controls and encryption.
- Failing to patch operating systems on EC2 instances; AWS never patches guest virtual machines on your behalf.

## Remember
- AWS is responsible for security OF the cloud (physical hardware, facilities, and hypervisors).
- The customer is responsible for security IN the cloud (customer data, IAM, guest OS patching, and firewall rules).
- Independent compliance reports validating AWS infrastructure can be downloaded via AWS Artifact.
