---
slug: vpc-endpoints-and-connections
title: "VPC endpoints and connections"
topic: amazon-vpc
kind: concept
summary: "Reach S3 from private subnets without the internet, use AWS services through PrivateLink, and connect the café's VPC to other VPCs and to its shops."
goal: "Explain gateway and interface endpoints and their costs, compare VPC peering with Transit Gateway, and choose Site-to-Site VPN, Client VPN or Direct Connect."
requires: [route-tables-and-gateways, security-groups-and-network-acls]
api: ["aws ec2 create-vpc-endpoint"]
aliases: [vpc-peering-and-endpoints]
tags: [vpc, vpc-endpoints, privatelink, peering, transit-gateway, vpn]
related: [route-tables-and-gateways, s3-buckets-and-objects, secrets-manager-and-parameter-store, project-ordering-app]
---
## Why you need it

> **Key idea:** a private subnet should reach **AWS services** and **other networks** without being opened to the **internet**.

The café's API instances sit in private subnets with only a local route (lesson 11.2). That's what
the café wants for security, but the API still has to read menu photos from S3, and later the
café's shops will want to reach the ordering system over a private link. This lesson covers both:
**endpoints** to AWS services, and **connections** to other networks.

## Gateway endpoints

> **Key idea:** a **gateway endpoint** adds a **route** to **S3** or **DynamoDB**, and it's **free**.

A **gateway endpoint** gives a VPC a private path to **Amazon S3** or **Amazon DynamoDB**, the only
two services that support this type. You choose route tables, and AWS adds a route to each: the
destination is an AWS-managed **prefix list** (the service's address ranges in the Region) and the
target is the endpoint. No internet gateway or NAT gateway is involved. The VPC docs state that
there's no additional charge for gateway endpoints.

For the café, one command gives both private subnets a route to S3, through `cafe-private-rt`:

```bash
aws ec2 create-vpc-endpoint --vpc-id "$VPC" \
  --service-name com.amazonaws.eu-west-1.s3 \
  --route-table-ids "$PRIV_RT" \
  --tag-specifications 'ResourceType=vpc-endpoint,Tags=[{Key=Name,Value=cafe-s3},{Key=Project,Value=cafe}]'
```

`Gateway` is the default endpoint type. Without `--policy-document`, AWS attaches a default
**endpoint policy** allowing full access to the service; a custom one can limit which buckets
are reachable through the endpoint. Two details from the docs:

- The prefix list belongs to one Region, so the endpoint reaches S3 in `eu-west-1` only.
- In a route table that also sends `0.0.0.0/0` to an internet gateway, the endpoint route takes
  precedence for S3 in that Region.

Amazon Linux 2023 keeps its package repositories in S3 in each Region, so the same endpoint also
lets private instances run `dnf install`.

## Interface endpoints

> **Key idea:** an **interface endpoint** (**AWS PrivateLink**) puts a **network interface** for a service **inside your subnet**; it's charged per hour and per GB.

Most other AWS services, such as Secrets Manager (lesson 13.1), are reached through **interface
endpoints**, built on **AWS PrivateLink**. An interface endpoint creates network interfaces with
private addresses in the subnets you choose. With **private DNS** turned on, the service's usual
name resolves to those addresses, so the SDK needs no changes. Interface endpoints have security groups like any network interface.

The cost differs from a gateway endpoint: AWS bills each interface endpoint for every hour in each
Availability Zone, plus each GB processed. For one or two services, that's often less than a NAT
gateway; for many services, a NAT gateway can be simpler. Lesson 13.3 makes that choice for the
café's project.

> **You might think:** "S3 traffic from a private subnet needs a NAT gateway."
>
> **Actually:** for S3 and DynamoDB in the same Region, a gateway endpoint does it for free. A NAT
> gateway would charge for every hour and every GB of the same traffic.

## VPC to VPC

> **Key idea:** **peering** joins **two** VPCs; a **transit gateway** is a **hub** for many.

Sooner or later there are more VPCs: a separate one for testing, or one in another account. Two
ways to join them:

- **VPC peering** connects exactly two VPCs, in the same or different accounts and Regions, so they
  route to each other's private addresses. Peering isn't **transitive**: if A peers with B and B
  with C, A still can't reach C. The VPCs' ranges must not overlap. Creating a peering connection
  is free; data crossing zones or Regions is charged.
- **AWS Transit Gateway** is a regional **hub**: VPCs, VPN connections and Direct Connect attach to
  it, and it routes between them. With more than a handful of VPCs, one hub is easier than a mesh of
  peering connections.

## Your own networks

> **Key idea:** **Site-to-Site VPN** links a **network**, **Client VPN** links a **person**, **Direct Connect** is a **dedicated line**.

The café has shops with tills and an office. Three services connect such places to a VPC:

| Service | Connects | How |
|---|---|---|
| AWS Site-to-Site VPN | A whole network, such as a shop | An IPsec tunnel over the internet |
| AWS Client VPN | One person's laptop | An OpenVPN-based client app |
| AWS Direct Connect | A data center | A dedicated fiber connection at a Direct Connect location, bypassing internet providers |

```flow
v: cafe-vpc | 10.0.0.0/16, eu-west-1 @primary
s3: Amazon S3 | menu photos @green
sh: Shop network | tills @neutral
la: Manager's laptop @neutral
v -> s3: gateway endpoint
sh -> v: Site-to-Site VPN
la -> v: Client VPN
```

For the café, a Site-to-Site VPN per shop would fit if tills ever need private access to the API;
Direct Connect is for organizations with data centers and steady, heavy traffic. All of these need
address ranges that don't overlap the VPC's, which is why lesson 11.1 asked you to pick
`10.0.0.0/16` carefully.

## Common mistakes

- **A NAT gateway just for S3.** Use a gateway endpoint; it's free.
- **Creating the endpoint but not choosing route tables.** Only subnets whose route tables have the
  endpoint route use it.
- **Expecting peering to pass traffic through.** It isn't transitive; use a transit gateway.
- **Overlapping address ranges.** They block peering and VPN routing alike.
- **Forgetting interface endpoint costs.** Each one is charged per hour in every zone it uses.

## Recap

- Gateway endpoints add a free route from chosen route tables to S3 or DynamoDB in the same Region.
- Interface endpoints (PrivateLink) put network interfaces for a service in your subnets; they cost
  per hour per zone and per GB.
- VPC peering joins two VPCs, isn't transitive and needs non-overlapping ranges; Transit Gateway is
  a hub for many.
- Site-to-Site VPN connects networks, Client VPN connects people, Direct Connect is a dedicated
  line.
- The café uses a gateway endpoint for S3 and keeps its private subnets off the internet.

**You now know how the café's VPC reaches AWS services and other networks privately.** Next,
chapter 12 turns from networks to permissions: lesson 12.1 applies least privilege to the café's
people and code.
