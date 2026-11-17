---
slug: security-groups-vs-nacls
title: "Security Groups vs Network ACLs"
topic: networking-vpc
kind: concept
summary: "Master stateful instance-level security groups and stateless subnet-level Network Access Control Lists."
tags: ['security-groups', 'nacls', 'firewall', 'stateful']
related: ['vpc-architecture-and-cidrs', 'subnets-public-and-private', 'defense-in-depth-on-aws']
---

> **In one line:** Security Groups are stateful firewalls at the instance level; Network ACLs are stateless firewalls at the subnet boundary.

## The idea
AWS implements two complementary virtual firewall layers to control inbound and outbound traffic within a VPC:

- **Security Groups (Instance / ENI Level):**
  - Act as a virtual firewall for your compute instances at the Elastic Network Interface (ENI) level.
  - **Stateful:** If an inbound request is permitted, return response traffic is **automatically allowed** regardless of outbound rules. Conversely, if an outbound request is sent, the incoming response is automatically allowed.
  - **Allow-Only:** You can only define `Allow` rules. You cannot create explicit `Deny` rules.
  - All rules are evaluated together before deciding whether to permit traffic.
- **Network Access Control Lists (NACLs, Subnet Level):**
  - Act as a perimeter firewall controlling traffic entering and leaving an entire **subnet**.
  - **Stateless:** Return traffic is not automatically allowed; you must explicitly define both inbound AND outbound rules.
  - Support both **Allow and Deny** rules.
  - Rules are evaluated in **numerical order** (from lowest number to highest). The first matching rule immediately determines the verdict.

## See it
| Feature | Security Group | Network ACL (NACL) |
|---|---|---|
| Scope | Instance / Network Interface (ENI) | Subnet boundary |
| Rule Types | Allow rules only (no Deny) | Both Allow and Deny rules |
| Statefulness | Stateful (return traffic auto-allowed) | Stateless (outbound return must be allowed) |
| Rule Evaluation | All rules evaluated simultaneously | Evaluated in numerical order (lowest first) |
| Default Configuration | Inbound denied, outbound allowed | Default NACL allows all inbound and outbound |

```bash
# Create a Security Group allowing inbound HTTP (port 80)
aws ec2 create-security-group \
  --group-name WebSecurityGroup \
  --description "Allow HTTP traffic" \
  --vpc-id vpc-0123456789abcdef0

aws ec2 authorize-security-group-ingress \
  --group-id sg-0123456789abcdef0 \
  --protocol tcp --port 80 --cidr 0.0.0.0/0
```

## Go deeper
Because NACLs support explicit Deny rules, they are the primary tool for blocking specific malicious IP addresses or hostile CIDR blocks that are attacking your application. You insert an explicit `Deny` rule with a low rule number (e.g. Rule 50) before your general Allow rules.

Enterprise networking teams manage multi-VPC connectivity at scale using AWS Transit Gateway. Instead of managing complex mesh peering connections across dozens of VPCs, a Transit Gateway acts as a central cloud router connecting VPCs, on-premises data centers via Direct Connect, and SD-WAN branch offices through a single centralized routing hub with granular route table isolation.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Forgetting ephemeral ports in custom NACLs; stateless NACLs require opening outbound ephemeral ports (1024–65535) for client responses.
- Attempting to write an explicit Deny rule in a Security Group; Security Groups are allow-only.

## Remember
- Security Groups are stateful virtual firewalls operating at the instance/ENI level.
- Network ACLs are stateless firewalls operating at the subnet boundary and evaluated in numerical order.
- NACLs support explicit Deny rules, making them ideal for blocking malicious IP addresses.
