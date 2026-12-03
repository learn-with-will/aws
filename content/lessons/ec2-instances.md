---
slug: ec2-instances
title: "EC2 instances"
topic: amazon-ec2
kind: task
summary: "Run the café API on an EC2 instance: the latest Amazon Linux image by name, a free-plan type, a security group, user data, and a look inside."
goal: "Launch an instance with run-instances using a public SSM image parameter and user data, open a port, connect with EC2 Instance Connect, and terminate it."
requires: [compute-options, aws-cli, budgets-and-billing-alerts]
api: ["aws ec2 run-instances", "aws ec2 authorize-security-group-ingress", "aws ec2-instance-connect ssh"]
aliases: [ec2-virtual-servers, amis-and-bootstrapping, ec2-key-pairs-and-connecting]
tags: [ec2, instances, ami, user-data, security-groups, amazon-linux]
related: [instance-types-and-ebs-volumes, ec2-costs, security-groups-and-network-acls, roles-for-ec2]
---
## Why you need it

> **Key idea:** an EC2 **instance** is a virtual server, and you look after **everything** on it.

Lesson 6.1 chose a virtual server as the first home for the café's API: the "lift and shift" of the
back-office machine. In Amazon EC2 (Elastic Compute Cloud) a virtual server is called an
**instance**. You choose its operating system and size; from then on you install software, apply
updates and keep the app running, as on a server you own.

This lesson launches one with a single command, installs the API while it boots, and connects to
it to look inside. Then it deletes everything, because a running instance costs money.

## What an instance needs

> **Key idea:** four choices: an **image**, an **instance type**, a **network** with a **security group**, and optional **user data**.

| Choice | The café's answer |
|---|---|
| Image | Amazon Linux 2023 |
| Instance type | `t3.micro` |
| Network | The Region's default VPC |
| Security group | `cafe-api-sg`: port 80 |
| User data | A script that installs the API |

Every account has a **default VPC** (virtual private cloud: your own private network in AWS) in
each Region, with a public subnet in each Availability Zone. An instance launched there gets a
public IP address by default. Chapter 11 builds the café's own network; for now, the default one
is enough.

## The image

> **Key idea:** look the image up by **name** with a public **SSM parameter**, never by a copied AMI ID.

An **AMI** (Amazon Machine Image) is the template for an instance's disk: the operating system and
anything installed on it. Each AMI has an ID such as `ami-0abcdef1234567890`, and the IDs differ
between Regions and change with every new release. A copied ID points at an old image or fails
in another Region.

Instead, AWS publishes **public parameters** in AWS Systems Manager (SSM) that always point at the
latest AMI in the current Region. Pass the parameter's name with the `resolve:ssm:` prefix and EC2
looks up the ID itself:

```text
resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64
```

**Amazon Linux 2023 (AL2023)** is AWS's own Linux, supported until 30 June 2029. Its predecessor,
Amazon Linux 2, reached end of support on 30 June 2026, so don't start anything new on it.

The image and the instance type must match in **architecture**. The name above ends in `x86_64`,
which fits `t3.micro` (an Intel processor). For `t4g.micro` (AWS's own Arm processor, Graviton)
you'd use the name ending in `arm64`. Lesson 6.3 explains how to read type names. Both types are
on the free plan's list as of December 2026; `aws ec2 describe-instance-types` with the filter
`Name=free-tier-eligible,Values=true` shows the current list.

## User data

> **Key idea:** **user data** is a script that runs **once, as root**, the first time the instance boots.

The script must start with `#!` and the shell to run it. AL2023 offers Node.js 22 and 24 as
packages named after their version, so `dnf install -y nodejs24` installs Node.js 24, with its
program at `/usr/bin/node-24`. This script writes a small version of the café API and runs it as a
service that restarts if it stops:

```bash
#!/bin/bash
# cafe-ec2/user-data.sh: runs once, as root, on first boot
dnf install -y nodejs24
mkdir -p /opt/cafe-api
cat > /opt/cafe-api/server.js <<'JS'
const http = require("node:http");
const menu = [{ id: "latte", name: "Latte", price: 3.5 }, { id: "tea", name: "Tea", price: 2.2 }];
http.createServer((req, res) => {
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

The scripts run as root, so they need no `sudo`. User data is limited to 16 KB. Its output goes to
`/var/log/cloud-init-output.log` on the instance, the first place to look when something didn't
install.

## Try it

You need the AWS CLI signed in as your administrative user (lesson 2.5) and the budget from lesson
5.2. Work in Bash in a folder `cafe-ec2` that holds `user-data.sh`. **Cost:** `t3.micro` is on the
free plan; the instance's public IPv4 address is charged by the hour, like every public IPv4
address in AWS. On the free plan both come out of your credits. Step 6 deletes everything.

**Step 1. A security group.** A **security group** is a firewall around an instance: it lets in
only what a rule allows (lesson 11.3 covers it in full). Without `--vpc-id`, it's created in the
default VPC:

```bash
export AWS_REGION=eu-west-1
SG=$(aws ec2 create-security-group \
  --group-name cafe-api-sg \
  --description "Cafe API: HTTP from anywhere, SSH from me" \
  --tag-specifications 'ResourceType=security-group,Tags=[{Key=Project,Value=cafe}]' \
  --query GroupId --output text)
aws ec2 authorize-security-group-ingress \
  --group-id "$SG" --protocol tcp --port 80 --cidr 0.0.0.0/0
MYIP=$(curl -s https://checkip.amazonaws.com)
aws ec2 authorize-security-group-ingress \
  --group-id "$SG" --protocol tcp --port 22 --cidr "$MYIP/32"
```

`0.0.0.0/0` means "any IPv4 address": right for a public web API. SSH (port 22) is open only to
your own address; `/32` means exactly that one address. `checkip.amazonaws.com` is AWS's service
that tells you your public IP.

**Step 2. Launch the instance.**

```bash
ID=$(aws ec2 run-instances \
  --image-id resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 \
  --instance-type t3.micro \
  --security-group-ids "$SG" \
  --user-data file://user-data.sh \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=cafe-api},{Key=Project,Value=cafe}]' \
  --query 'Instances[0].InstanceId' --output text)
aws ec2 wait instance-running --instance-ids "$ID"
IP=$(aws ec2 describe-instances --instance-ids "$ID" \
  --query 'Reservations[0].Instances[0].PublicIpAddress' --output text)
echo "$ID $IP"
```

The `Name` tag is the name the console shows. `wait instance-running` returns once the instance is
running, but user data may still be installing.

**Step 3. Call the API.** After a minute or two:

```bash
curl "http://$IP/menu"
```

```text
{"shop":"Corner Café","items":[{"id":"latte","name":"Latte","price":3.5},{"id":"tea","name":"Tea","price":2.2}]}
```

**Step 4. Look inside.** `aws ec2-instance-connect ssh` pushes a temporary SSH key to the instance
(it's valid for 60 seconds) and connects with your own SSH client; AL2023 includes EC2 Instance
Connect, and its user is `ec2-user`. The last three lines run on the instance:

```bash
aws ec2-instance-connect ssh --instance-id "$ID"
sudo tail -n 5 /var/log/cloud-init-output.log
systemctl status cafe-api
exit
```

**Step 5. See what you're paying for.** The instance has a root disk (an EBS volume, lesson 6.3)
and a public IPv4 address:

```bash
aws ec2 describe-instances --instance-ids "$ID" \
  --query 'Reservations[0].Instances[0].[InstanceType,State.Name,PublicIpAddress]' --output text
```

**Step 6. Delete it.** Lesson 6.4 explains why *stop* isn't enough. **Terminate** deletes the
instance, and the root volume created with it, and charges end:

```bash
aws ec2 terminate-instances --instance-ids "$ID"
aws ec2 wait instance-terminated --instance-ids "$ID"
aws ec2 delete-security-group --group-id "$SG"
```

A terminated instance stays visible in the list for a short while. In PowerShell, set variables
with `$SG = aws ...` and end continued lines with a backtick instead of `\`.

## Key pairs

> **Key idea:** a **key pair** is the long-lived alternative: AWS keeps the **public** key, you keep the **private** one.

EC2 Instance Connect needs no key pair: each connection gets a fresh key. The classic way is a
**key pair** that you create in EC2 (RSA or ED25519 for Linux) and name with `--key-name` at
launch. EC2 stores the public key; you download the private key once and keep it safe. EC2 keeps no
copy of the private key, so a lost one can't be recovered. Lesson 12.2 shows a third way that needs no open SSH
port at all: Session Manager.

> **You might think:** "Opening port 22 to `0.0.0.0/0` is fine, because SSH needs a key anyway."
>
> **Actually:** `0.0.0.0/0` lets anyone on the internet try to connect, and passwords, keys and
> the SSH server itself are then all that stands in the way. AWS's security group rules reference
> suggests your computer's public IPv4 address, or your network's range, as the source for SSH.

## Common mistakes

- **Hard-coding an AMI ID.** It's Region-specific and goes stale; use the public parameter.
- **An image and a type with different architectures.** `x86_64` images need x86 types such as
  `t3`; `arm64` images need Graviton types such as `t4g`.
- **Testing before user data has finished.** Give it a minute, then read
  `/var/log/cloud-init-output.log`.
- **Using `sudo` in user data.** The script already runs as root.
- **Leaving the instance running.** Terminate it when you're done; the budget only warns.

## Recap

- An instance needs an image, an instance type, a network with a security group, and optional
  user data.
- `resolve:ssm:/aws/service/ami-amazon-linux-latest/...` always finds the latest Amazon Linux 2023
  image in the current Region.
- User data runs once, as root, on first boot; its output is in `/var/log/cloud-init-output.log`.
- Security group rules let traffic in: port 80 for everyone, port 22 only for you.
- `aws ec2-instance-connect ssh` connects with a temporary key; key pairs are the long-lived option.
- Terminating an instance deletes it and its root volume, and ends the charges.

**You now know how to run the café's API on an EC2 instance.** Next, lesson 6.3 explains what
`t3.micro` means and where the instance keeps its data.
