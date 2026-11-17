---
slug: subnets-public-and-private
title: "Public and Private Subnets"
topic: networking-vpc
kind: technique
summary: "Segment VPCs into AZ-specific subnets: public subnets for internet facing services, private for apps."
tags: ['subnets', 'public-subnet', 'private-subnet', 'architecture']
related: ['vpc-architecture-and-cidrs', 'internet-and-nat-gateways', 'security-groups-vs-nacls']
---

> **In one line:** Subnets divide a VPC across Availability Zones into public internet-facing tiers and isolated private tiers.

## The idea
A VPC spans an entire Region, but individual **Subnets** exist strictly inside a **single Availability Zone**. You divide your VPC's IP address space into subnets to segment network traffic and isolate resources:

- **Public Subnet:** A subnet whose associated route table contains an explicit route to an **Internet Gateway (IGW)** (`0.0.0.0/0 -> igw-xxxx`). Resources launched in a public subnet can receive public IP addresses and communicate directly with the public internet. Used for public Application Load Balancers, API gateways, and bastion hosts.
- **Private Subnet:** A subnet whose route table **does not** contain a direct route to an Internet Gateway. Resources launched here receive only private IP addresses and are completely unreachable from the public internet. Used for application backend services, microservice containers, and production databases (RDS, DynamoDB, Redis).
- Multi-AZ Best Practice: For high availability, always create at least two public subnets and two private subnets spanning at least two distinct Availability Zones (e.g. Public-1A, Public-1B, Private-1A, Private-1B).

## See it
```bash
# Create a public subnet in us-east-1a
aws ec2 create-subnet \
  --vpc-id vpc-0123456789abcdef0 \
  --cidr-block 10.0.1.0/24 \
  --availability-zone us-east-1a \
  --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=Public-1A}]'

# Create a private subnet in us-east-1a
aws ec2 create-subnet \
  --vpc-id vpc-0123456789abcdef0 \
  --cidr-block 10.0.10.0/24 \
  --availability-zone us-east-1a \
  --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=Private-1A}]'
```

| Subnet Type | Route Table Target for 0.0.0.0/0 | Public IP Assigned | Typical Workloads |
|---|---|---|---|
| Public Subnet | Internet Gateway (`igw-xxxx`) | Yes | ALBs, NAT Gateways, public web proxies |
| Private Subnet | NAT Gateway (`nat-xxxx`) or None | No (Private IP only) | Backend application servers, APIs, ECS tasks |
| Isolated Subnet | None (Local VPC route only) | No | Database instances (RDS, Aurora), HSMs |

## Go deeper
Subnets in AWS are defined by their route table associations. By default, every new subnet associates with the VPC's Main Route Table. Best practices dictate creating custom route tables for public and private subnets so routing rules can be modified independently without unintentional cross-contamination.

Enterprise networking teams manage multi-VPC connectivity at scale using AWS Transit Gateway. Instead of managing complex mesh peering connections across dozens of VPCs, a Transit Gateway acts as a central cloud router connecting VPCs, on-premises data centers via Direct Connect, and SD-WAN branch offices through a single centralized routing hub with granular route table isolation.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Placing relational databases in a public subnet; databases should strictly reside in private subnets with no route to an Internet Gateway.
- A subnet cannot span multiple Availability Zones; multi-AZ architectures require creating separate subnets in each target AZ.

## Remember
- Subnets reside in a single Availability Zone and subdivide the VPC CIDR block.
- A public subnet has a route to an Internet Gateway; a private subnet does not.
- Enterprise multi-tier architectures place databases and applications strictly in private subnets.
