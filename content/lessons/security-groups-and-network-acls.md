---
slug: security-groups-and-network-acls
title: "Security groups and network ACLs"
topic: amazon-vpc
kind: task
summary: "Decide which traffic is allowed: stateful security groups that point at each other from load balancer to API to database, and stateless network ACLs."
goal: "Compare security groups and network ACLs, build the café's three chained security groups, add a network ACL deny rule, and delete the practice network."
requires: [route-tables-and-gateways, amazon-rds-for-postgresql]
api: ["authorize-security-group-ingress", "aws ec2 create-network-acl-entry", "aws rds create-db-subnet-group"]
aliases: [security-groups-vs-nacls]
tags: [vpc, security-groups, network-acls, firewall, networking]
related: [route-tables-and-gateways, traffic-that-doesnt-arrive, application-load-balancers, amazon-rds-for-postgresql]
---
## Why you need it

> **Key idea:** routes decide where traffic **can** go; **security groups** and **network ACLs** decide whether it's **allowed**.

After lesson 11.2, the café's public subnets have a route to the internet. A route isn't
permission, though: traffic still has to pass two kinds of firewall. The café wants a strict chain:
anyone may reach the load balancer, only the load balancer may reach the API, and only the API may
reach the database.

## Security groups

> **Key idea:** a **security group** is a firewall on each **network interface**: **allow** rules only, and **stateful**.

You met security groups in lesson 6.2. Their rules, from the VPC docs:

- Each rule **allows** a protocol and port range from a **source** (inbound) or to a
  **destination** (outbound). There are no deny rules: anything not allowed is dropped.
- A new security group has **no inbound rules** and one outbound rule allowing all traffic.
- Security groups are **stateful**: if a request is allowed in, its response is allowed out,
  whatever the outbound rules say, and the other way round.
- A security group belongs to one VPC, and its name must be unique within that VPC.

A rule's source can be an address range, such as `0.0.0.0/0`, or **another security group**. A
rule with a security group as its source allows traffic from every resource that has that group,
using their private addresses. That's how the café chains its tiers without writing down a single
IP address:

| Security group | Inbound rule | Attached to |
|---|---|---|
| `cafe-alb-sg` | TCP 80 from `0.0.0.0/0` | The load balancer (7.2) |
| `cafe-api-sg` | TCP 80 from `cafe-alb-sg` | The API instances |
| `cafe-db-sg` | TCP 5432 from `cafe-api-sg` | `cafe-db` |

```sequence
@steps
actor i: Customer | the internet @neutral
actor a: Load balancer | cafe-alb-sg @blue
actor p: API | cafe-api-sg @primary
i -> a: GET /menu on port 80
note a: allowed: 80 from 0.0.0.0/0
a -> p: GET /menu on port 80
note p: allowed: source has cafe-alb-sg
i -> p: GET /menu, straight to the API
note p: no rule matches: dropped
```

When the Auto Scaling group adds a fourth API instance, it gets `cafe-api-sg`, and the database
lets it in at once. Nobody edits a rule.

## Network ACLs

> **Key idea:** a **network ACL** filters traffic at the **subnet** edge, with numbered **allow and deny** rules, and it's **stateless**.

A **network ACL** (access control list) is attached to subnets: every subnet has exactly one, and
the VPC's **default network ACL** allows all traffic in and out. Its rules work differently from a
security group's:

| | Security group | Network ACL |
|---|---|---|
| Applies to | Network interfaces | Subnets |
| Rules | Allow only | Allow and deny |
| Order | All rules are considered | Lowest number first; the first match decides |
| State | Stateful | Stateless |

Stateless means a network ACL remembers nothing. If it allows a request in on port 80, the
response going out is checked again, and it goes to the client's **ephemeral port**, a temporary
port the client picked. The VPC docs note that many Linux kernels use ports 32768–61000 and that
requests from Elastic Load Balancing use 1024–65535. A custom network ACL therefore needs outbound
rules for those ports, and a new custom network ACL denies everything until you add rules.

> **You might think:** "Network ACLs are the stronger firewall, so the café should use both
> everywhere."
>
> **Actually:** security groups do the everyday work. The café keeps the default network ACL and
> uses a deny rule only for what security groups can't do: blocking a specific address range at
> the subnet edge.

## Try it

You need the terminal from lessons 11.1 and 11.2. **Cost:** none. The last step deletes the
practice network; lesson 13.3 builds the final one.

**Step 1. The three security groups.**

```bash
mksg() {  # mksg <name> <description>: create a group in cafe-vpc, print its ID
  aws ec2 create-security-group --vpc-id "$VPC" --group-name "$1" --description "$2" \
    --tag-specifications "ResourceType=security-group,Tags=[{Key=Project,Value=cafe}]" \
    --query GroupId --output text
}
ALB_SG=$(mksg cafe-alb-sg "Cafe load balancer: HTTP from anywhere")
API_SG=$(mksg cafe-api-sg "Cafe API: HTTP from the load balancer only")
DB_SG=$(mksg cafe-db-sg "Cafe database: PostgreSQL from the API only")
```

**Step 2. Chain them.**

```bash
aws ec2 authorize-security-group-ingress --group-id "$ALB_SG" \
  --protocol tcp --port 80 --cidr 0.0.0.0/0
aws ec2 authorize-security-group-ingress --group-id "$API_SG" \
  --protocol tcp --port 80 --source-group "$ALB_SG"
aws ec2 authorize-security-group-ingress --group-id "$DB_SG" \
  --protocol tcp --port 5432 --source-group "$API_SG"
```

**Step 3. A DB subnet group in the private subnets.** This is where lesson 13.3 puts `cafe-db`:

```bash
aws rds create-db-subnet-group --db-subnet-group-name cafe-db-subnets \
  --db-subnet-group-description "Cafe database: private subnets" \
  --subnet-ids "$PRIV_A" "$PRIV_B" --tags Key=Project,Value=cafe
```

**Step 4. A deny rule in the network ACL.** Suppose requests flood in from `203.0.113.0/24`. Rule
90 comes before the default network ACL's allow-all rule 100:

```bash
NACL=$(aws ec2 describe-network-acls \
  --filters "Name=vpc-id,Values=$VPC" "Name=default,Values=true" \
  --query 'NetworkAcls[0].NetworkAclId' --output text)
aws ec2 create-network-acl-entry --network-acl-id "$NACL" --ingress \
  --rule-number 90 --protocol -1 --rule-action deny --cidr-block 203.0.113.0/24
aws ec2 describe-network-acls --network-acl-ids "$NACL" \
  --query 'NetworkAcls[0].Entries[?Egress==`false`].[RuleNumber,RuleAction,CidrBlock]' --output text
```

The list shows rule 90 `deny`, rule 100 `allow`, and the final `*` rule, shown as 32767, `deny`.

**Step 5. Delete the practice network.** Dependents go first; deleting the VPC also removes its
main route table, default network ACL and default security group:

```bash
aws rds delete-db-subnet-group --db-subnet-group-name cafe-db-subnets
for sg in "$DB_SG" "$API_SG" "$ALB_SG"; do
  aws ec2 delete-security-group --group-id "$sg"
done
for s in "$PUB_A" "$PUB_B" "$PRIV_A" "$PRIV_B"; do
  aws ec2 delete-subnet --subnet-id "$s"
done
aws ec2 delete-route-table --route-table-id "$PUB_RT"
aws ec2 delete-route-table --route-table-id "$PRIV_RT"
aws ec2 detach-internet-gateway --internet-gateway-id "$IGW" --vpc-id "$VPC"
aws ec2 delete-internet-gateway --internet-gateway-id "$IGW"
aws ec2 delete-vpc --vpc-id "$VPC"
```

`cafe-db-sg` goes first because `cafe-api-sg` can't be deleted while another group's rule refers
to it.

## Common mistakes

- **Opening the API or database to `0.0.0.0/0`.** Use the previous tier's security group as the
  source.
- **A custom network ACL without ephemeral ports.** Requests get in, responses never get out.
- **Expecting a security group to deny.** It can only allow; deny with a network ACL.
- **Wrong rule numbers.** In a network ACL, a lower-numbered allow beats a later deny.
- **Deleting a security group that others refer to.** Delete or change the referring rule first.

## Recap

- Security groups sit on network interfaces, allow only, and are stateful.
- A security group can be the source of another group's rule: ALB → API → database, with no
  addresses.
- Network ACLs sit on subnets, allow and deny, run in number order, and are stateless, so responses
  need ephemeral-port rules.
- The default network ACL allows everything; a new custom one denies everything.
- `cafe-db-subnets` puts the database in the private subnets.

**You now know how the café allows exactly the traffic it needs.** Next, lesson 11.4 tracks down
traffic that should arrive but doesn't.
