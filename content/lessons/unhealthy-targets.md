---
slug: unhealthy-targets
title: "Unhealthy targets"
topic: load-balancing-and-auto-scaling
kind: troubleshoot
summary: "The ALB answers 502, 503 or 504 and every target is unhealthy. Read the reason codes, then fix the path, port, security group, user data or grace period."
goal: "Diagnose unhealthy ALB targets from status codes and reason codes, and fix health check settings, security groups, failed user data and grace periods."
requires: [application-load-balancers, auto-scaling-groups]
api: ["aws elbv2 describe-target-health", "aws elbv2 modify-target-group", "aws ec2-instance-connect ssh"]
tags: [alb, health-checks, troubleshooting, auto-scaling, security-groups]
related: [application-load-balancers, auto-scaling-groups, traffic-that-doesnt-arrive, cloudwatch-logs]
---
## What you see

> **Key idea:** customers get a **5xx** from the load balancer, and the target group shows **every target unhealthy**.

The café rebuilds lesson 7.3's setup with a few small changes. The order page breaks. Calling the
load balancer shows why:

```bash
curl -i "http://$DNS/menu"
```

The status line shows **502**, **503** or **504** instead of 200. The response comes from the ALB itself, not from the café API. In the EC2 console, the target group
`cafe-api-tg` lists its targets as **unhealthy**. In the Auto Scaling group's **Activity** tab,
instances are launched, terminated and launched again, over and over.

Sometimes the page even works while every target is unhealthy. That isn't a contradiction: lesson
7.1 explained that an ALB whose targets are **all** unhealthy **fails open** and sends requests to
all of them anyway.

## Why it happens

> **Key idea:** the status code tells you **how** the ALB failed to reach a target; the **reason code** tells you **why** the health check failed.

AWS's troubleshooting guide for ALBs lists what each status code means:

| Customer sees | The ALB… | Typical cause in the café's setup |
|---|---|---|
| 502 Bad Gateway | was refused by the target, or got a broken response | Nothing listens on the port: the app didn't start, or the port is wrong |
| 503 Service Unavailable | had no registered targets, or only `unused` ones | Instances keep being replaced; the group isn't attached to the target group |
| 504 Gateway Timeout | couldn't connect within 10 seconds | A security group drops the ALB's traffic |

Every target's health also carries a **reason code**. Codes starting with `Target` come from the
target side, those starting with `Elb` from the load balancer:

- `Target.Timeout`: no answer before the timeout. Usual cause: `cafe-api-sg` doesn't admit
  `cafe-alb-sg`.
- `Target.ResponseCodeMismatch`: answered with the wrong status. Usual cause: the health check
  path is `/`, which the API answers with 404.
- `Target.FailedHealthChecks`: health checks failed. Usual cause: nothing listens, because user
  data failed or the port is wrong.
- `Elb.InitialHealthChecking`: still checking a new target. Nothing is wrong yet; wait.

One more cause hides behind all of them. With ELB health checks and **no grace period** (the CLI's
default of 0), Auto Scaling terminates each new instance before Node.js has even installed. The
targets never get the chance to turn healthy, and with no usable targets left the ALB can answer 503.

## How to fix it

> **Key idea:** read the **reason code** first, then fix the one setting it points to.

**Step 1. Read the target health.** This is the first command to run every time:

```bash
TG=$(aws elbv2 describe-target-groups --names cafe-api-tg \
  --query 'TargetGroups[0].TargetGroupArn' --output text)
aws elbv2 describe-target-health --target-group-arn "$TG" \
  --query 'TargetHealthDescriptions[].[Target.Id,TargetHealth.State,TargetHealth.Reason,TargetHealth.Description]' \
  --output table
```

For `Target.ResponseCodeMismatch`, the description names the code the target returned, such as
`Health checks failed with these codes: [404]`.

**Step 2. Check the health check settings.** Path, port and expected code must match what the API
does: `/health`, the traffic port, `200`.

```bash
aws elbv2 describe-target-groups --target-group-arns "$TG" \
  --query 'TargetGroups[0].[Port,HealthCheckPath,HealthCheckPort,Matcher.HttpCode]' --output text
aws elbv2 modify-target-group --target-group-arn "$TG" --health-check-path /health
```

**Step 3. Check the security-group chain** for `Target.Timeout` and 504s. `cafe-api-sg` needs a rule
for port 80 whose source is `cafe-alb-sg`. List its rules, and add that one if it's missing:

```bash
aws ec2 describe-security-groups --group-names cafe-api-sg \
  --query 'SecurityGroups[0].IpPermissions[].[FromPort,ToPort,UserIdGroupPairs[0].GroupId]' --output text
ALB_SG=$(aws ec2 describe-security-groups --group-names cafe-alb-sg \
  --query 'SecurityGroups[0].GroupId' --output text)
aws ec2 authorize-security-group-ingress --group-name cafe-api-sg \
  --protocol tcp --port 80 --source-group "$ALB_SG"
```

**Step 4. Stop the replacement loop**, so instances live long enough to be checked:

```bash
aws autoscaling update-auto-scaling-group --auto-scaling-group-name cafe-api-asg \
  --health-check-grace-period 300
aws autoscaling describe-scaling-activities --auto-scaling-group-name cafe-api-asg \
  --max-items 5 --query 'Activities[].Cause' --output text
```

The activity causes say why each instance was terminated, for example after failing an ELB health
check.

**Step 5. Check the user data** for `Target.FailedHealthChecks` and 502s. AWS's advice for
instances that keep failing is to launch one **outside** the group and investigate it there. Use
the same template, with a temporary security group that allows SSH from your address, as in lesson
6.2:

```bash
DEBUG_SG=$(aws ec2 create-security-group --group-name cafe-debug-sg \
  --description "Cafe debug: SSH from me" --query GroupId --output text)
aws ec2 authorize-security-group-ingress --group-id "$DEBUG_SG" \
  --protocol tcp --port 22 --cidr "$(curl -s https://checkip.amazonaws.com)/32"
ID=$(aws ec2 run-instances --launch-template LaunchTemplateName=cafe-api-lt \
  --security-group-ids "$DEBUG_SG" \
  --query 'Instances[0].InstanceId' --output text)
aws ec2 wait instance-running --instance-ids "$ID"
aws ec2-instance-connect ssh --instance-id "$ID"
```

On the instance, `sudo tail -n 20 /var/log/cloud-init-output.log` shows what the user data
printed, and `systemctl status cafe-api` and `curl -i localhost/health` show whether the API runs.
A package name with a typo, or a `listen()` on a different port from the target group's, shows up
here at once. Fix the script, create a new template version, start an instance refresh (lesson
7.3), then delete the debug instance and `cafe-debug-sg`.

> **You might think:** "Turning off ELB health checks will stop the instances being replaced."
>
> **Actually:** it stops the replacing, but the targets stay unhealthy and customers still see
> errors. Fix the cause; use the grace period to give new instances time.

## Recap

- 502 means the target refused or broke the connection; 503 means no usable targets; 504 means the
  connection timed out.
- `describe-target-health` gives each target's state and reason code: always read it first.
- `Target.ResponseCodeMismatch` points at the health check path; `Target.Timeout` at security groups.
- A missing grace period makes Auto Scaling replace instances before they can start.
- Investigate failing user data on a separate instance launched from the same template.

**You now know how to bring unhealthy targets back.** Next, chapter 8 runs code without servers:
lesson 8.1 introduces AWS Lambda.
