---
slug: vpcs-and-subnets
title: "VPCs and subnets"
topic: amazon-vpc
kind: task
summary: "The café's own private network on AWS: address ranges in plain words, the default VPC, and a VPC with public and private subnets in two zones."
goal: "Read CIDR notation, explain the default VPC, create a VPC with public and private subnets in two Availability Zones, and count usable addresses."
requires: [availability-zones, ec2-instances, amazon-rds-for-postgresql]
api: ["aws ec2 create-vpc", "aws ec2 create-subnet", "aws ec2 describe-subnets"]
aliases: [vpc-architecture-and-cidrs, subnets-public-and-private]
tags: [vpc, subnets, cidr, networking, default-vpc]
related: [route-tables-and-gateways, security-groups-and-network-acls, availability-zones, ec2-instances]
---
## Why you need it

> **Key idea:** a **VPC** is the café's **own private network** in AWS; every instance and database sits inside one.

The café API (lesson 6.2) and the database (lesson 10.2) both ran in the **default VPC**, a network
AWS created for you. It works, but everything in it is reachable from the internet unless a
security group says no. The café wants a network it designed itself: web traffic arrives in one
place, and the database sits where the internet has no route at all.

A **VPC** (virtual private cloud) is a virtual network dedicated to your account, logically
isolated from all other networks in AWS. It belongs to one Region. This chapter builds the café's
own, `cafe-vpc`.

## Address ranges in plain words

> **Key idea:** **CIDR** notation like `10.0.0.0/16` means "every address that **starts with** the first **16 bits**".

An IPv4 address has 32 bits, written as four numbers from 0 to 255. A **CIDR block** names a range
of addresses: the number after the slash says how many leading bits are fixed. The fewer bits are
fixed, the larger the range:

| Block | Count | Range |
|---|---|---|
| 10.0.0.0/16 | 65,536 | 10.0.0.0 to 10.0.255.255 |
| 10.0.1.0/24 | 256 | 10.0.1.0 to 10.0.1.255 |
| 10.0.1.0/28 | 16 | 10.0.1.0 to 10.0.1.15 |

In `10.0.0.0/16` the first 16 bits, `10.0`, are fixed; in `10.0.1.0/24`, the first 24, `10.0.1`.

Each extra bit halves the range. A VPC's block must be between `/16` and `/28`. AWS recommends a
**private** range from RFC 1918, such as `10.0.0.0/16`: addresses that are never used on the public
internet. Choose one that doesn't overlap any other network you may connect later, such as the
café's office (lesson 11.5): overlapping networks can't be joined.

## Subnets

> **Key idea:** a **subnet** is a slice of the VPC's range in **one** Availability Zone.

A **subnet** takes part of the VPC's range, and each subnet lives entirely in one Availability
Zone. To survive a zone failure, the café needs subnets in two zones, and it needs two kinds:

- **Public subnets** for what the internet must reach: the load balancer (lesson 7.2).
- **Private subnets** for the API instances and the database, with no direct route from the
  internet.

What makes a subnet public is its **route** to an internet gateway, which lesson 11.2 adds. Until
then, all four subnets below are private in practice.

```flow
v: cafe-vpc | 10.0.0.0/16, eu-west-1 @primary
pa: cafe-public-a | 10.0.1.0/24, eu-west-1a @blue
pb: cafe-public-b | 10.0.2.0/24, eu-west-1b @blue
qa: cafe-private-a | 10.0.11.0/24, eu-west-1a @amber
qb: cafe-private-b | 10.0.12.0/24, eu-west-1b @amber
v -> pa
v -> pb
v -> qa
v -> qb
```

The plan leaves gaps (`10.0.3.0` to `10.0.10.255`, and everything above `10.0.12.255`) for subnets
the café may need later. You can't change a subnet's range after creating it.

## Addresses AWS keeps

> **Key idea:** in every subnet, AWS reserves the **first four** addresses and the **last** one.

In `10.0.1.0/24`, the VPC docs list five addresses you can't use:

| Address | Reserved for |
|---|---|
| `10.0.1.0` | The network address |
| `10.0.1.1` | The VPC router |
| `10.0.1.2` | The Amazon DNS server |
| `10.0.1.3` | Future use |
| `10.0.1.255` | Broadcast, which VPCs don't support |

So a `/24` subnet holds 251 usable addresses, and the smallest allowed subnet, a `/28`, holds only
11. Size subnets with room to grow: an Auto Scaling group, a load balancer and a database all take
addresses.

## The default VPC

> **Key idea:** the **default VPC** is ready-made and **public** by default; the café's VPC is **private** unless you open it.

Each Region in your account has a default VPC with the range `172.31.0.0/16` and a `/20` default
subnet in each Availability Zone. Its default subnets are public: their route table sends internet
traffic to an internet gateway, and instances launched there get a public IPv4 address. That's why
lesson 6.2's instance could be reached at once.

A VPC you create has none of that. You decide which subnets get a route to the internet, and
instances in its subnets don't get public addresses unless you ask for them.

## Try it

You need the AWS CLI signed in as your administrative user. **Cost:** VPCs, subnets, route tables,
internet gateways and security groups have no charge; the resources you put in them do. Lesson
11.3 deletes the whole network at the end.

**Step 1. The VPC.**

```bash
export AWS_REGION=eu-west-1
VPC=$(aws ec2 create-vpc --cidr-block 10.0.0.0/16 \
  --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=cafe-vpc},{Key=Project,Value=cafe}]' \
  --query Vpc.VpcId --output text)
echo "$VPC"
```

**Step 2. Four subnets in two zones.** The `Name` tag is what the console shows:

```bash
PUB_A=$(aws ec2 create-subnet --vpc-id "$VPC" --cidr-block 10.0.1.0/24 \
  --availability-zone eu-west-1a --query Subnet.SubnetId --output text \
  --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=cafe-public-a},{Key=Project,Value=cafe}]')
PUB_B=$(aws ec2 create-subnet --vpc-id "$VPC" --cidr-block 10.0.2.0/24 \
  --availability-zone eu-west-1b --query Subnet.SubnetId --output text \
  --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=cafe-public-b},{Key=Project,Value=cafe}]')
PRIV_A=$(aws ec2 create-subnet --vpc-id "$VPC" --cidr-block 10.0.11.0/24 \
  --availability-zone eu-west-1a --query Subnet.SubnetId --output text \
  --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=cafe-private-a},{Key=Project,Value=cafe}]')
PRIV_B=$(aws ec2 create-subnet --vpc-id "$VPC" --cidr-block 10.0.12.0/24 \
  --availability-zone eu-west-1b --query Subnet.SubnetId --output text \
  --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=cafe-private-b},{Key=Project,Value=cafe}]')
```

**Step 3. Check.**

```bash
aws ec2 describe-subnets --filters "Name=vpc-id,Values=$VPC" \
  --query 'Subnets[].[Tags[?Key==`Name`]|[0].Value,CidrBlock,AvailabilityZone,AvailableIpAddressCount]' \
  --output table
```

Each subnet shows 251 available addresses: 256 minus the five AWS keeps.

Keep this terminal open: lessons 11.2 and 11.3 use `$VPC` and the four subnet variables. If you
close it, find the IDs again with `describe-subnets` and set the variables by hand.

## Common mistakes

- **A VPC range that overlaps another network.** You can't peer or connect overlapping networks
  later; pick a range nobody else uses.
- **Subnets in only one zone.** A zone failure then takes everything down.
- **Subnets that are too small.** A `/28` has 11 usable addresses.
- **Calling a subnet "public" because of its name.** Only a route to an internet gateway makes it
  public.
- **Deleting the default VPC "to be safe".** Earlier lessons and many tools expect it. If it's
  gone, `aws ec2 create-default-vpc` creates a new one.

## Recap

- A VPC is your own isolated network in one Region; a subnet is part of its range in one zone.
- CIDR `/16` fixes 16 bits (65,536 addresses); each extra bit halves the range.
- AWS reserves five addresses in every subnet: the first four and the last.
- The default VPC (`172.31.0.0/16`) is public by default; a VPC you create is private until you add
  routes.
- `cafe-vpc` (`10.0.0.0/16`) has public and private subnets in `eu-west-1a` and `eu-west-1b`.

**You now know how to lay out the café's network.** Next, lesson 11.2 gives the public subnets their
way to the internet with route tables and an internet gateway.
