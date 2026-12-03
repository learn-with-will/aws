---
slug: application-load-balancers
title: "Application Load Balancers"
topic: load-balancing-and-auto-scaling
kind: task
summary: "Put an Application Load Balancer in front of two café instances in two zones: a /health check, a target group, a listener and a chain of security groups."
goal: "Create an internet-facing ALB with the CLI, a target group with a health check path, a listener, and security groups that let only the ALB reach the instances."
requires: [elastic-load-balancing, ec2-instances]
api: ["aws elbv2 create-target-group", "aws elbv2 create-load-balancer", "aws elbv2 create-listener"]
aliases: [target-groups-and-health-checks]
tags: [alb, elb, target-groups, health-checks, security-groups]
related: [elastic-load-balancing, auto-scaling-groups, unhealthy-targets, security-groups-and-network-acls]
---
## Why you need it

> **Key idea:** two instances in **two zones**, one **load balancer** in front, and only the load balancer may **reach** them.

Lesson 7.1 explained what a load balancer does. Now the café builds one. By the end of this lesson,
customers will call one DNS name, an **Application Load Balancer** (ALB) named `cafe-alb` will pass
each request to one of two API instances in different Availability Zones, and nobody on the
internet will be able to reach those instances directly.

## The pieces

> **Key idea:** **subnets** in two zones, a **target group** with a health check, a **listener**, and two **security groups**.

Everything goes into the **default VPC**, the network every Region gives your account. It has one
**default subnet** in each Availability Zone; lesson 11.1 explains subnets and builds the café's
own network. You'll create:

| Resource | Name | Job |
|---|---|---|
| Security group | `cafe-alb-sg` | Lets HTTP from anywhere into the ALB |
| Security group | `cafe-api-sg` | Lets HTTP into the instances from `cafe-alb-sg` only |
| Two instances | `cafe-api` | Run the API, one per zone |
| Target group | `cafe-api-tg` | The instances on port 80, checked on `/health` |
| Load balancer | `cafe-alb` | Internet-facing, in two subnets |
| Listener | HTTP :80 | Forwards everything to `cafe-api-tg` |

## The security-group chain

> **Key idea:** a security group rule can name **another security group** as its source.

In lesson 6.2, `cafe-api-sg` allowed port 80 from `0.0.0.0/0`. Behind a load balancer that's no
longer needed. Instead of an address range, a rule can name another security group as its
**source**: "allow port 80 from anything that has `cafe-alb-sg`". Only the ALB's nodes have it.

```flow
net: Internet | anyone @neutral
alb: cafe-alb-sg | 80 from 0.0.0.0/0 @primary
api: cafe-api-sg | 80 from cafe-alb-sg @blue
net -> alb: HTTP :80
alb -> api: HTTP :80
```

The rule follows the group, not addresses, so it keeps working when ELB changes its nodes'
addresses as it scales. Lesson 11.3 adds the third link, `cafe-db-sg`, for the database.

> **You might think:** "The instances still have public IP addresses, so anyone can reach them."
>
> **Actually:** an address alone lets nothing in. `cafe-api-sg` has no rule for the internet, so
> direct requests are dropped. The instances keep public addresses here only so they can download
> Node.js; chapter 11 moves them into private subnets.

## A health check path

> **Key idea:** `/health` answers **200 ok** only when the **API itself** is running.

The ALB's default check requests `/`, and the café API answers `/` with 404, so every target would
fail. The new `user-data.sh` adds a `/health` route that returns `200 ok`, and an `x-served-by`
header with the instance's host name, so you can watch the ALB take turns:

```bash
#!/bin/bash
# cafe-lb/user-data.sh: lesson 6.2's API plus /health and an x-served-by header
dnf install -y nodejs24
mkdir -p /opt/cafe-api
cat > /opt/cafe-api/server.js <<'JS'
const http = require("node:http");
const os = require("node:os");
const menu = [{ id: "latte", name: "Latte", price: 3.5 }, { id: "tea", name: "Tea", price: 2.2 }];
http.createServer((req, res) => {
  res.setHeader("x-served-by", os.hostname());
  if (req.url === "/health") { res.writeHead(200, { "content-type": "text/plain" }); return res.end("ok"); }
  const ok = req.method === "GET" && req.url === "/menu";
  res.writeHead(ok ? 200 : 404, { "content-type": "application/json" });
  res.end(ok ? JSON.stringify({ shop: "Corner Café", items: menu }) : "{}");
}).listen(process.env.PORT || 80);
JS
cat > /etc/systemd/system/cafe-api.service <<'UNIT'
[Service]
ExecStart=/usr/bin/node-24 /opt/cafe-api/server.js
Restart=always
[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable --now cafe-api
```

## Try it

You need the AWS CLI signed in as your administrative user (lesson 2.5) and Bash in a folder
`cafe-lb` that holds the `user-data.sh` above. **Cost:** the two `t3.micro` instances are on the
free plan; their public IPv4 addresses and the load balancer are charged by the hour, from your
credits on the free plan. Keep everything for lesson 7.3, which ends by deleting it.

**Step 1. The default VPC and two subnets in different zones.**

```bash
export AWS_REGION=eu-west-1
VPC=$(aws ec2 describe-vpcs --filters Name=is-default,Values=true \
  --query 'Vpcs[0].VpcId' --output text)
SUBNETS=$(aws ec2 describe-subnets \
  --filters Name=vpc-id,Values="$VPC" Name=default-for-az,Values=true \
  --query 'sort_by(Subnets,&AvailabilityZone)[0:2].SubnetId' --output text)
read -r SUBNET_A SUBNET_B <<< "$SUBNETS"
echo "$VPC $SUBNET_A $SUBNET_B"
```

**Step 2. The two security groups.**

```bash
TAGS='ResourceType=security-group,Tags=[{Key=Project,Value=cafe}]'
ALB_SG=$(aws ec2 create-security-group --group-name cafe-alb-sg \
  --description "Cafe ALB: HTTP from anywhere" --vpc-id "$VPC" \
  --tag-specifications "$TAGS" --query GroupId --output text)
aws ec2 authorize-security-group-ingress --group-id "$ALB_SG" \
  --protocol tcp --port 80 --cidr 0.0.0.0/0
API_SG=$(aws ec2 create-security-group --group-name cafe-api-sg \
  --description "Cafe API: HTTP from the ALB only" --vpc-id "$VPC" \
  --tag-specifications "$TAGS" --query GroupId --output text)
aws ec2 authorize-security-group-ingress --group-id "$API_SG" \
  --protocol tcp --port 80 --source-group "$ALB_SG"
```

**Step 3. One instance in each subnet.** A small function avoids typing the launch twice:

```bash
launch() {
  aws ec2 run-instances \
    --image-id resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 \
    --instance-type t3.micro --subnet-id "$1" \
    --security-group-ids "$API_SG" --user-data file://user-data.sh \
    --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=cafe-api},{Key=Project,Value=cafe}]' \
    --query 'Instances[0].InstanceId' --output text
}
ID_A=$(launch "$SUBNET_A")
ID_B=$(launch "$SUBNET_B")
aws ec2 wait instance-running --instance-ids "$ID_A" "$ID_B"
```

**Step 4. The target group.** It checks `/health` every 15 seconds and needs two passes in a row,
so new targets turn healthy faster than with the defaults:

```bash
TG=$(aws elbv2 create-target-group --name cafe-api-tg \
  --protocol HTTP --port 80 --vpc-id "$VPC" --target-type instance \
  --health-check-path /health --health-check-interval-seconds 15 \
  --healthy-threshold-count 2 --tags Key=Project,Value=cafe \
  --query 'TargetGroups[0].TargetGroupArn' --output text)
aws elbv2 register-targets --target-group-arn "$TG" \
  --targets Id="$ID_A" Id="$ID_B"
```

**Step 5. The load balancer and its listener.** Without `--scheme`, an ALB is internet-facing:

```bash
ALB=$(aws elbv2 create-load-balancer --name cafe-alb \
  --subnets "$SUBNET_A" "$SUBNET_B" --security-groups "$ALB_SG" \
  --tags Key=Project,Value=cafe \
  --query 'LoadBalancers[0].LoadBalancerArn' --output text)
aws elbv2 create-listener --load-balancer-arn "$ALB" \
  --protocol HTTP --port 80 \
  --default-actions Type=forward,TargetGroupArn="$TG"
aws elbv2 wait load-balancer-available --load-balancer-arns "$ALB"
aws elbv2 wait target-in-service --target-group-arn "$TG"
```

The last wait returns once both targets are healthy, a few minutes after launch: user data has to
install Node.js first.

**Step 6. Check.**

```bash
aws elbv2 describe-target-health --target-group-arn "$TG" \
  --query 'TargetHealthDescriptions[].[Target.Id,TargetHealth.State]' --output table
DNS=$(aws elbv2 describe-load-balancers --load-balancer-arns "$ALB" \
  --query 'LoadBalancers[0].DNSName' --output text)
curl "http://$DNS/menu"
for i in 1 2 3 4; do
  curl -s -o /dev/null -D - "http://$DNS/menu" | grep -i x-served-by
done
```

Both targets show `healthy`, the menu comes back through the ALB, and `x-served-by` alternates
between the two instances' host names: the ALB's default routing takes turns (round robin). Now
try one instance directly:

```bash
IP_A=$(aws ec2 describe-instances --instance-ids "$ID_A"   --query 'Reservations[0].Instances[0].PublicIpAddress' --output text)
curl --max-time 5 "http://$IP_A/menu"
```

It times out, because `cafe-api-sg` admits only the ALB.

If you stop here instead of going on to lesson 7.3, delete everything in this order:

```bash
aws elbv2 delete-load-balancer --load-balancer-arn "$ALB"
aws elbv2 wait load-balancers-deleted --load-balancer-arns "$ALB"
aws elbv2 delete-target-group --target-group-arn "$TG"
aws ec2 terminate-instances --instance-ids "$ID_A" "$ID_B"
aws ec2 wait instance-terminated --instance-ids "$ID_A" "$ID_B"
aws ec2 delete-security-group --group-id "$API_SG"
aws ec2 delete-security-group --group-id "$ALB_SG"
```

If deleting `cafe-alb-sg` reports a dependency, the load balancer's network interfaces are still
being removed; try again a minute later.

## Common mistakes

- **Both subnets in one zone.** `create-load-balancer` needs subnets in at least two zones.
- **No health check path.** The default `/` returns 404 from the café API, so no target turns healthy.
- **Port 80 open to the world on the instances.** Use the ALB's security group as the source.
- **Calling the ALB before the targets are healthy.** Wait for `target-in-service` first.

## Recap

- An ALB needs subnets in two zones, a target group, a listener and a security group.
- A target group holds the instances and the health check; `/health` tests the app itself.
- The listener's default action forwards requests to the target group.
- `cafe-api-sg` accepts traffic only from `cafe-alb-sg`, so the ALB is the only way in.
- Customers use the ALB's DNS name; the ALB takes turns between healthy targets.

**You now know how to put a load balancer in front of the café API.** Next, lesson 7.3 lets an Auto
Scaling group launch and replace those instances for you.
