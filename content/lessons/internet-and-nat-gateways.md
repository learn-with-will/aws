---
slug: internet-and-nat-gateways
title: "Internet Gateways and NAT Gateways"
topic: networking-vpc
kind: technique
summary: "Attach Internet Gateways for public traffic and deploy NAT Gateways for outbound private traffic."
tags: ['igw', 'nat-gateway', 'routing', 'route-tables']
related: ['subnets-public-and-private', 'vpc-architecture-and-cidrs', 'security-groups-vs-nacls']
---

> **In one line:** Internet Gateways enable two-way public traffic, while NAT Gateways permit outbound-only internet for private subnets.

## The idea
Routing traffic in and out of a VPC relies on two critical gateway components:

- **Internet Gateway (IGW):** A horizontally scaled, highly available, redundant VPC component that enables communication between resources in your VPC and the internet.
  - Exactly **one Internet Gateway** can be attached to a VPC.
  - Performs network address translation (NAT) between private instance IPs and allocated public/elastic IPs.
  - Supports **two-way communication**: instances can initiate outbound connections to the internet, and internet clients can initiate inbound connections to instances (subject to security group rules).
- **NAT Gateway (Network Address Translation):** A managed AWS service deployed in a **public subnet**.
  - Allows instances in a **private subnet** to initiate outbound IPv4 connections to the internet (e.g. to download OS security patches, install npm/pip packages, or call third-party APIs).
  - **Blocks inbound traffic initiated from the internet**: outside internet users cannot establish a direct connection to instances behind the NAT Gateway.
  - Requires an allocated Elastic IP address and is managed, scaled, and maintained automatically by AWS.

## See it
```bash
# Create an Internet Gateway and attach it to your VPC
aws ec2 create-internet-gateway \
  --tag-specifications 'ResourceType=internet-gateway,Tags=[{Key=Name,Value=Prod-IGW}]'
aws ec2 attach-internet-gateway \
  --internet-gateway-id igw-0123456789abcdef0 \
  --vpc-id vpc-0123456789abcdef0

# Allocate an Elastic IP and create a NAT Gateway in your public subnet
aws ec2 allocate-address --domain vpc
aws ec2 create-nat-gateway \
  --subnet-id subnet-public1a-id \
  --allocation-id eipalloc-0123456789abcdef0

# Add a route in the private route table pointing 0.0.0.0/0 to the NAT Gateway
aws ec2 create-route \
  --route-table-id rtb-private-id \
  --destination-cidr-block 0.0.0.0/0 \
  --gateway-id nat-0123456789abcdef0
```

> **Tip:** Deploy one NAT Gateway per Availability Zone in multi-AZ architectures to prevent cross-AZ traffic charges and ensure high availability if one AZ fails.

## Go deeper
A NAT Gateway is an AZ-specific resource. If the AZ hosting your NAT Gateway suffers an outage, private subnets routing through it lose internet connectivity. To build a fault-tolerant multi-AZ architecture, deploy independent NAT Gateways in each Availability Zone and configure zone-specific private route tables.

Enterprise networking teams manage multi-VPC connectivity at scale using AWS Transit Gateway. Instead of managing complex mesh peering connections across dozens of VPCs, a Transit Gateway acts as a central cloud router connecting VPCs, on-premises data centers via Direct Connect, and SD-WAN branch offices through a single centralized routing hub with granular route table isolation.

## Watch out
- Deploying a NAT Gateway in a private subnet; a NAT Gateway MUST be placed in a public subnet with a route to an Internet Gateway.
- NAT Gateways incur both an hourly provisioned charge and a per-gigabyte data processing fee; avoid routing large internal S3 transfers through NAT.

## Remember
- An Internet Gateway enables bidirectional communication between public subnets and the internet.
- A NAT Gateway enables outbound-only internet connectivity for instances in private subnets.
- NAT Gateways must be placed in a public subnet with an allocated Elastic IP address.
