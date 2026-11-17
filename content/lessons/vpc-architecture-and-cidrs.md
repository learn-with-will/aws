---
slug: vpc-architecture-and-cidrs
title: "VPC Architecture and CIDR Blocks"
topic: networking-vpc
kind: concept
summary: "Build private isolated virtual networks in AWS using RFC 1918 IPv4 CIDR blocks spanning all AZs."
tags: ['vpc', 'cidr', 'networking', 'ip-addressing']
related: ['subnets-public-and-private', 'internet-and-nat-gateways', 'security-groups-vs-nacls']
---

> **In one line:** An Amazon VPC is a logically isolated virtual network defined by an IPv4 CIDR block that spans an entire Region.

## The idea
**Amazon Virtual Private Cloud (Amazon VPC)** allows you to provision a logically isolated section of the AWS Cloud where you can launch AWS resources in a virtual network that you define. You retain complete control over your virtual networking environment, including selection of IP address ranges, creation of subnets, and configuration of route tables and network gateways.

VPC networking fundamentals:
- **Regional Scope:** A VPC is tied to a specific AWS Region and automatically spans **all Availability Zones** within that Region.
- **CIDR Blocks (Classless Inter-Domain Routing):** When creating a VPC, you assign an IPv4 CIDR block. AWS supports netmask sizes between `/16` (65,536 IP addresses) and `/28` (16 IP addresses).
- **Private IP Standards (RFC 1918):** AWS strongly recommends using private address ranges that do not overlap with public internet IPs or corporate on-premises networks:
  - `10.0.0.0/8` (e.g. `10.0.0.0/16`)
  - `172.16.0.0/12` (e.g. `172.31.0.0/16` - default VPC range)
  - `192.168.0.0/16` (e.g. `192.168.1.0/24`)
- **Default VPC:** Every AWS account includes a default VPC in every Region with a `/16` CIDR (`172.31.0.0/16`) and pre-configured public subnets in each AZ for immediate experimentation.

## See it
```bash
# Create a production custom VPC with a /16 CIDR block (65,536 addresses)
aws ec2 create-vpc \
  --cidr-block 10.0.0.0/16 \
  --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=ProductionVPC}]'

# Enable DNS resolution and hostnames within the VPC
aws ec2 modify-vpc-attribute --vpc-id vpc-0123456789abcdef0 --enable-dns-hostnames '{"Value": true}'
aws ec2 modify-vpc-attribute --vpc-id vpc-0123456789abcdef0 --enable-dns-support '{"Value": true}'
```

| CIDR Prefix | Subnet Mask | Total IPv4 Addresses | Use Case |
|---|---|---|---|
| `10.0.0.0/16` | 255.255.0.0 | 65,536 | Standard production VPC size |
| `10.0.1.0/24` | 255.255.255.0 | 256 (251 usable) | Standard tier subnet (web, app, db) |
| `10.0.1.0/28` | 255.255.255.240 | 16 (11 usable) | Minimum allowable VPC subnet size |

## Go deeper
In every VPC subnet created, AWS reserves **5 IP addresses** automatically for routing and network services:
1. `.0` - Network address.
2. `.1` - VPC internal router.
3. `.2` - Amazon DNS server (AmazonProvidedDNS).
4. `.3` - Future internal AWS use.
5. `.255` - Network broadcast address (broadcast is not supported in VPC).
Therefore, a `/24` subnet provides 251 usable IP addresses, not 256.

Enterprise networking teams manage multi-VPC connectivity at scale using AWS Transit Gateway. Instead of managing complex mesh peering connections across dozens of VPCs, a Transit Gateway acts as a central cloud router connecting VPCs, on-premises data centers via Direct Connect, and SD-WAN branch offices through a single centralized routing hub with granular route table isolation.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Choosing overlapping CIDR blocks across accounts or on-premises networks makes future VPC Peering or Direct Connect impossible without complex NAT re-architecting.
- Sizing subnets too small (e.g. /28); running out of private IP addresses halts new instance launches and auto-scaling events.

## Remember
- A VPC is a logically isolated virtual network scoped to an entire AWS Region.
- VPC IPv4 CIDR block sizes range from /16 (65,536 IPs) down to /28 (16 IPs).
- AWS reserves the first 4 and last 1 IP addresses in every subnet (5 total).
