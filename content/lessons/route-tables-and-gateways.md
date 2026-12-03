---
slug: route-tables-and-gateways
title: "Route tables and gateways"
topic: amazon-vpc
kind: task
summary: "Give the café's public subnets a way to the internet and keep the private ones closed: route tables, an internet gateway, and what a NAT gateway costs."
goal: "Explain route tables and the local route, attach an internet gateway, route public subnets through it, and choose between a NAT gateway and VPC endpoints."
requires: [vpcs-and-subnets]
api: ["aws ec2 create-internet-gateway", "aws ec2 create-route", "aws ec2 associate-route-table"]
aliases: [internet-and-nat-gateways]
tags: [vpc, route-tables, internet-gateway, nat-gateway, networking]
related: [vpcs-and-subnets, security-groups-and-network-acls, vpc-endpoints-and-connections, traffic-that-doesnt-arrive]
---
## Why you need it

> **Key idea:** a subnet is **public** or **private** only because of its **route table**.

After lesson 11.1, `cafe-vpc` has four subnets and no way out: nothing in them can reach the
internet, and the internet can't reach them. The café needs the opposite for each kind: its
public subnets must take web traffic for the load balancer, and its private subnets must stay
unreachable. Both are decided by **routes**.

## Route tables

> **Key idea:** a **route table** says where traffic **goes next**, by destination; every one has a **local** route for the VPC itself.

A **route table** is a list of **routes**. Each route has a **destination** (a CIDR block) and a
**target** (where to send matching traffic). Each subnet is associated with exactly one route table.

Every route table has a **local route** for the VPC's own range, so all subnets in a VPC can reach
each other. When several routes match, the **most specific** one wins: a `/24` beats a `/16`, and
everything beats `0.0.0.0/0`, which matches any IPv4 address.

Each VPC also has a **main route table**. Any subnet that isn't explicitly associated with another
route table uses the main one. That's a trap: change the main table and every unassociated subnet
changes with it. The café gives each kind of subnet its own route table and leaves the main one
alone.

| Route table | Destination | Target |
|---|---|---|
| `cafe-public-rt` | `10.0.0.0/16` | `local` |
| | `0.0.0.0/0` | Internet gateway |
| `cafe-private-rt` | `10.0.0.0/16` | `local` |

The two public subnets use `cafe-public-rt`; the two private subnets use `cafe-private-rt`.

## The internet gateway

> **Key idea:** an **internet gateway** connects the VPC to the internet; a route to it makes a subnet **public**.

An **internet gateway** is attached to one VPC. AWS describes it as horizontally scaled, redundant
and highly available, so it's not something that fails or needs sizing. It does two things:

- It's the **target** for internet traffic in a route table.
- For IPv4, it performs **network address translation (NAT)**: an instance only knows its private
  address, and the gateway maps it to the instance's public IPv4 address on the way out, and back
  on the way in.

So a resource in a subnet can talk to the internet only if both are true: its subnet routes
`0.0.0.0/0` to an internet gateway, and it has a public IPv4 address. A route without a public
address, or a public address without a route, doesn't work.

> **You might think:** "A private subnet is private because its instances have no public IP."
>
> **Actually:** it's the route. An instance with a public address in a subnet without an internet
> gateway route still can't be reached. AWS's definition is simply that a public subnet has a
> direct route to an internet gateway.

## Getting out without getting in

> **Key idea:** a **NAT gateway** lets private instances start connections **out**, never **in**, and it's charged **by the hour and by the GB**.

Private instances sometimes need to reach out: to download packages, or to call an AWS API. A
**NAT gateway** allows exactly that: instances in private subnets can connect to services outside
the VPC, but nothing outside can start a connection to them. A standard (zonal) public NAT gateway
sits in a public subnet with an **Elastic IP address**, and the private route table sends
`0.0.0.0/0` to it. AWS has also added **regional NAT gateways**, which span the zones you use and
need no public subnet of their own.

A NAT gateway is charged for every hour it exists and for every GB it processes, even when the café
is closed. A zonal one also lives in one zone; if that zone fails, private subnets in other zones
lose their way out, which is why AWS suggests one per zone.

The café keeps that traffic small. Much of what its private instances reach is **Amazon S3**
(menu photos, and the Amazon Linux package repositories, which are hosted in S3), and a free
**gateway endpoint** gives private subnets a route to S3 without a NAT gateway (lesson 11.5). Other
AWS services, such as Secrets Manager, need a NAT gateway or an interface endpoint; lesson 13.3 uses
one NAT gateway, and deletes it at the end.

For IPv6, an **egress-only internet gateway** plays the NAT gateway's role: outbound IPv6
connections only. The café uses IPv4 only.

## Try it

You need the terminal from lesson 11.1 with `$VPC`, `$PUB_A`, `$PUB_B`, `$PRIV_A` and `$PRIV_B`
set. **Cost:** none; the internet gateway, route tables and routes are free.

**Step 1. An internet gateway, attached to the VPC.**

```bash
IGW=$(aws ec2 create-internet-gateway \
  --tag-specifications 'ResourceType=internet-gateway,Tags=[{Key=Name,Value=cafe-igw},{Key=Project,Value=cafe}]' \
  --query InternetGateway.InternetGatewayId --output text)
aws ec2 attach-internet-gateway --internet-gateway-id "$IGW" --vpc-id "$VPC"
```

**Step 2. The public route table.** A new route table has only the local route; add the default
route to the gateway, then associate both public subnets:

```bash
PUB_RT=$(aws ec2 create-route-table --vpc-id "$VPC" \
  --tag-specifications 'ResourceType=route-table,Tags=[{Key=Name,Value=cafe-public-rt},{Key=Project,Value=cafe}]' \
  --query RouteTable.RouteTableId --output text)
aws ec2 create-route --route-table-id "$PUB_RT" \
  --destination-cidr-block 0.0.0.0/0 --gateway-id "$IGW"
aws ec2 associate-route-table --route-table-id "$PUB_RT" --subnet-id "$PUB_A"
aws ec2 associate-route-table --route-table-id "$PUB_RT" --subnet-id "$PUB_B"
```

**Step 3. The private route table.** Only the local route, on purpose:

```bash
PRIV_RT=$(aws ec2 create-route-table --vpc-id "$VPC" \
  --tag-specifications 'ResourceType=route-table,Tags=[{Key=Name,Value=cafe-private-rt},{Key=Project,Value=cafe}]' \
  --query RouteTable.RouteTableId --output text)
aws ec2 associate-route-table --route-table-id "$PRIV_RT" --subnet-id "$PRIV_A"
aws ec2 associate-route-table --route-table-id "$PRIV_RT" --subnet-id "$PRIV_B"
```

**Step 4. Check the routes.**

```bash
aws ec2 describe-route-tables --route-table-ids "$PUB_RT" "$PRIV_RT" \
  --query 'RouteTables[].[Tags[?Key==`Name`]|[0].Value,Routes[].[DestinationCidrBlock,GatewayId]]' \
  --output json
```

`cafe-public-rt` lists `10.0.0.0/16` to `local` and `0.0.0.0/0` to your `igw-` ID;
`cafe-private-rt` lists only the local route. Keep the terminal open for lesson 11.3.

## Common mistakes

- **Creating an internet gateway but no route.** Attached isn't enough; the subnet's route table
  needs `0.0.0.0/0` to it.
- **Editing the main route table.** Every subnet without its own association changes too.
- **A public subnet for the database "to make testing easier".** Test from inside the VPC instead.
- **A NAT gateway left running.** It's charged by the hour, used or not.
- **One zonal NAT gateway for two zones.** If its zone fails, the other zone loses its way out.

## Recap

- A route table sends traffic by destination; the most specific route wins, and every table has a
  local route for the VPC.
- Subnets without an explicit association use the main route table.
- A route to an internet gateway makes a subnet public; resources also need a public IPv4 address.
- A NAT gateway gives private subnets outbound-only access and is charged per hour and per GB.
- Gateway endpoints carry S3 traffic for free (11.5); other AWS services need NAT or interface endpoints.

**You now know how traffic finds its way in and out of the café's VPC.** Next, lesson 11.3 decides
which traffic is allowed, with security groups and network ACLs.
