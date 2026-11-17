---
slug: cloud-deployment-models
title: "Cloud Deployment Models"
topic: cloud-foundations
kind: concept
summary: "Distinguish public cloud, on-premises private infrastructure, and hybrid cloud architectures."
tags: ['deployment-models', 'hybrid', 'private-cloud', 'public-cloud']
related: ['cloud-computing-essentials', 'iaas-paas-saas', 'regions-and-availability-zones']
---

> **In one line:** Public cloud runs entirely on third-party infrastructure, private cloud runs dedicated on-premises, and hybrid connects both.

## The idea
Organizations deploy applications across three primary architectural models based on regulatory compliance, legacy systems, latency demands, and security requirements:

- **Public Cloud (All-in Cloud):** The entire application stack is designed, deployed, and run inside the cloud provider's shared infrastructure. Startups and modern cloud-native systems typically operate entirely in the public cloud to maximize elasticity and minimize management overhead.
- **On-Premises (Private Cloud):** Computing resources are deployed entirely inside a dedicated data center owned or leased by a single organization. While virtualization and automation can mimic cloud capabilities, the organization retains full CapEx costs, hardware maintenance, and physical security burdens.
- **Hybrid Cloud:** Integrates on-premises private data centers with public cloud environments through secure network connections like AWS Direct Connect or AWS Site-to-Site VPN. This enables organizations to keep sensitive legacy databases on-premises while bursting stateless compute into AWS.

Selecting the right deployment model depends on existing infrastructure investments, data compliance mandates, and operational maturity. Many enterprise migrations begin with a hybrid model before completing full cloud transitions.

## See it
| Feature | Public Cloud | Hybrid Cloud | Private / On-Premises |
|---|---|---|---|
| Location | AWS Global Infrastructure | On-premises + AWS | Dedicated corporate facility |
| Scalability | Virtually unlimited elasticity | Elastic burst to cloud | Constrained by purchased hardware |
| Capex Requirement | Zero upfront hardware CapEx | Existing CapEx + Cloud OpEx | Heavy ongoing hardware CapEx |
| Common Use Case | Modern web apps, SaaS, analytics | Regulated financial or legacy workloads | Air-gapped defense or legacy mainframes |

```bash
# Create a virtual private gateway to link an on-premises network to an AWS VPC
aws ec2 create-vpn-gateway --type ipsec.1 --availability-zone us-east-1a

# Attach the VPN gateway to your target VPC
aws ec2 attach-vpn-gateway \
  --vpn-gateway-id vgw-0123456789abcdef0 \
  --vpc-id vpc-0123456789abcdef0
```

## Go deeper
AWS Outposts brings native AWS hardware, services, APIs, and tooling directly into a customer's on-premises facility, delivering a consistent hybrid operating model for workloads requiring ultra-low single-digit millisecond latency to local machinery or local data processing requirements.

When evaluating cloud adoption at scale, enterprise teams implement Landing Zones through AWS Control Tower. A well-architected multi-account structure establishes automated Guardrails, centralizes security logging into dedicated audit accounts, and isolates development, staging, and production environments across independent billing and failure domains to ensure compliance and operational safety.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Hybrid architectures require robust networking; latency and data transfer costs between on-premises and AWS must be factored into system design.
- Private cloud marketing often mislabels simple virtualization (like VMware) as true cloud without self-service elasticity.

## Remember
- Public cloud runs completely on shared multi-tenant infrastructure provided by AWS.
- Hybrid cloud securely links on-premises legacy environments with AWS resources.
- Private cloud requires managing physical hardware, virtualization, and facilities yourself.
