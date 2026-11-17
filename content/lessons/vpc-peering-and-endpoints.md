---
slug: vpc-peering-and-endpoints
title: "VPC Peering and VPC Endpoints"
topic: networking-vpc
kind: technique
summary: "Route traffic between VPCs privately with Peering, and access AWS services via PrivateLink endpoints."
tags: ['vpc-peering', 'vpc-endpoints', 'privatelink', 'private-routing']
related: ['vpc-architecture-and-cidrs', 'internet-and-nat-gateways', 's3-bucket-policies-and-cors']
---

> **In one line:** VPC Peering connects two VPCs privately, while VPC Endpoints provide private access to AWS services without gateways.

## The idea
Routing traffic between isolated cloud networks securely without traversing the public internet requires specialized connectivity primitives:

- **VPC Peering:** A networking connection between two VPCs that enables routing traffic between them using private IPv4/IPv6 addresses.
  - Instances communicate as if they were in the same private network.
  - Works across different AWS accounts and different AWS Regions (Inter-Region Peering).
  - **No Transitive Peering:** If VPC A is peered with VPC B, and VPC B is peered with VPC C, **VPC A cannot talk to VPC C** through B. You must establish a direct peering connection between A and C, or adopt an AWS Transit Gateway.
- **VPC Endpoints (AWS PrivateLink):** Enables private connections between your VPC and supported AWS services without requiring an Internet Gateway, NAT Gateway, VPN, or public IP addresses.
  - **Gateway Endpoints:** Free route table targets available exclusively for **Amazon S3** and **Amazon DynamoDB**. Traffic routes directly across the AWS private network.
  - **Interface Endpoints (PrivateLink):** Deploys an Elastic Network Interface (ENI) with a private IP in your subnet for other AWS services (KMS, Secrets Manager, CloudWatch).

## See it
```bash
# Create a free Gateway VPC Endpoint for Amazon S3 in your private route table
aws ec2 create-vpc-endpoint \
  --vpc-id vpc-0123456789abcdef0 \
  --service-name com.amazonaws.us-east-1.s3 \
  --route-table-ids rtb-private-id

# Traffic to s3.us-east-1.amazonaws.com now stays strictly inside the private AWS network!
```

| Connectivity Option | Supported Targets | Routing Mechanism | Transitive Routing | Cost Model |
|---|---|---|---|---|
| VPC Peering | Another AWS VPC | Route table entry (`pcx-xxxx`) | No (point-to-point only) | Free peering; data transfer charges apply |
| Gateway Endpoint | S3 and DynamoDB only | Route table prefix list target | No | 100% Free (no hourly or data charges) |
| Interface Endpoint | Most AWS services & SaaS | Private ENI in your subnet | Yes (via VPN/Direct Connect) | Hourly fee per ENI + data processing |

## Go deeper
Gateway Endpoints for S3 and DynamoDB eliminate NAT Gateway bandwidth fees when downloading large datasets or backups. Because Gateway Endpoints are completely free, routing S3 traffic via a Gateway Endpoint instead of a NAT Gateway is a standard architectural cost optimization.

Enterprise networking teams manage multi-VPC connectivity at scale using AWS Transit Gateway. Instead of managing complex mesh peering connections across dozens of VPCs, a Transit Gateway acts as a central cloud router connecting VPCs, on-premises data centers via Direct Connect, and SD-WAN branch offices through a single centralized routing hub with granular route table isolation.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Expecting VPC Peering to be transitive; multi-VPC hub-and-spoke networks require an AWS Transit Gateway.
- VPC Peering fails if the two VPCs possess overlapping CIDR blocks (e.g. both using 10.0.0.0/16).

## Remember
- VPC Peering connects two VPCs privately without public internet traversal, but is non-transitive.
- Gateway Endpoints provide free, direct private routing to Amazon S3 and DynamoDB.
- Interface Endpoints (PrivateLink) provision private ENIs inside your subnets for AWS services.
