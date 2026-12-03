---
slug: auto-scaling-groups
title: "Auto Scaling groups"
topic: load-balancing-and-auto-scaling
kind: task
summary: "Let AWS keep the right number of café servers running: a launch template, a group behind the ALB, scaling for the lunch rush, and replacing sick ones."
goal: "Create a launch template and an Auto Scaling group with ELB health checks, add target tracking and a scheduled action, and roll out changes."
requires: [application-load-balancers, ec2-costs]
api: ["aws ec2 create-launch-template", "aws autoscaling put-scaling-policy"]
aliases: [asg-scaling-policies]
tags: [auto-scaling, launch-template, scaling-policies, health-checks, elasticity]
related: [application-load-balancers, unhealthy-targets, cloudwatch-alarms, high-availability]
---
## Why you need it

> **Key idea:** an **Auto Scaling group** keeps a **number** of instances running, **replaces** sick ones and **adds** more when it's busy.

In lesson 7.2 you launched the café's two instances by hand. If one of them breaks at night, it
stays broken until someone notices. At lunchtime, two may not be enough, and in the afternoon
they're mostly idle. That's the **elasticity** lesson 1.1 promised: capacity that follows demand.

**Amazon EC2 Auto Scaling** does this with an **Auto Scaling group**: a set of instances that AWS
launches from one recipe, keeps at the size you ask for, and registers with the load balancer.

## Launch templates

> **Key idea:** a **launch template** is the **recipe** for every instance the group starts.

A **launch template** stores the settings you passed to `run-instances` in lessons 6.2 and 7.2:
image, instance type, security groups, user data and tags. Launch templates are versioned; each
change makes a new version.

The image can be a public SSM parameter, written `resolve:ssm:…` as before. The template stores
the parameter, not an AMI ID, and EC2 looks the ID up each time it launches an instance. So every
new instance gets the latest Amazon Linux 2023 image without changing the template.

## Capacity

> **Key idea:** **minimum**, **maximum** and **desired** capacity: the group always aims for **desired**, inside the limits.

An Auto Scaling group has three numbers. For `cafe-api-asg`:

| Setting | Value | Meaning |
|---|---|---|
| Minimum | 2 | Never fewer, even at night |
| Desired | 2 | How many to run right now |
| Maximum | 4 | Never more, which also caps the bill |

You give the group subnets in two Availability Zones; it spreads instances evenly across them.
If a zone fails, it launches replacements in the other.

## Health checks and replacement

> **Key idea:** with **ELB health checks** on, the group replaces instances the **load balancer** reports as unhealthy.

By default, Auto Scaling only uses **EC2 status checks**: is the virtual machine running? An
instance whose API has crashed passes them. Setting the **health check type** to `ELB` adds the
target group's `/health` check: when the ALB reports an instance as unhealthy, the group
terminates it and launches a fresh one.

A new instance needs a few minutes to install Node.js before `/health` answers. The **health check
grace period** tells the group to wait that long before acting on failed checks. In the console it
defaults to 300 seconds, but with the CLI the default is **0**, which turns it off. Set it yourself.

> **You might think:** "Auto Scaling makes the app more powerful."
>
> **Actually:** it adds or replaces **whole instances**. If the app is slow because of a bug or a
> slow database, more instances won't help, and they cost more. Scaling fixes capacity problems,
> not code problems.

## Scaling policies

> **Key idea:** **target tracking** keeps a metric near a value; a **scheduled action** changes capacity at a time.

Auto Scaling offers several ways to change the desired capacity. The café uses two:

- A **target tracking** policy works like a thermostat. You pick a metric and a target, say
  average CPU at 50%, and Auto Scaling creates the CloudWatch alarms that add instances when CPU is
  above it and remove them when it's below. Predefined metrics include
  `ASGAverageCPUUtilization` and `ALBRequestCountPerTarget` (requests per instance).
- A **scheduled action** changes the capacity at set times, for load you can predict. The café
  knows lunch starts at 11:30. Schedules use cron expressions and default to UTC; give a time zone
  such as `Europe/Dublin` and they follow summer time too.

Policies can only move between the minimum and the maximum. AWS's rule with several target tracking policies:
scale out if **any** policy asks for it, scale in only if **all** of them agree.

## Instance refresh

> **Key idea:** an **instance refresh** replaces running instances **gradually** with ones from the new template.

Changing the launch template doesn't touch running instances; only new ones use it. To roll a
change out, such as a new version of `server.js` in the user data, start an **instance refresh**:
Auto Scaling replaces the instances in batches, keeping enough of them healthy to serve customers
throughout.

```bash
aws autoscaling start-instance-refresh --auto-scaling-group-name cafe-api-asg
```

## Try it

You need everything from lesson 7.2: the ALB, `cafe-api-tg`, both security groups and
`user-data.sh` in the folder `cafe-lb`. **Cost:** as in lesson 7.2; the last step deletes it all.

**Step 1. Find the resources again**, in case you're in a new shell, and terminate 7.2's two
hand-made instances: the group will launch its own.

```bash
export AWS_REGION=eu-west-1
TG=$(aws elbv2 describe-target-groups --names cafe-api-tg \
  --query 'TargetGroups[0].TargetGroupArn' --output text)
API_SG=$(aws ec2 describe-security-groups --filters Name=group-name,Values=cafe-api-sg \
  --query 'SecurityGroups[0].GroupId' --output text)
VPC=$(aws ec2 describe-vpcs --filters Name=is-default,Values=true \
  --query 'Vpcs[0].VpcId' --output text)
SUBNETS=$(aws ec2 describe-subnets \
  --filters Name=vpc-id,Values="$VPC" Name=default-for-az,Values=true \
  --query 'sort_by(Subnets,&AvailabilityZone)[0:2].SubnetId' --output text)
OLD=$(aws ec2 describe-instances \
  --filters Name=tag:Name,Values=cafe-api Name=instance-state-name,Values=running \
  --query 'Reservations[].Instances[].InstanceId' --output text)
aws elbv2 deregister-targets --target-group-arn "$TG" \
  --targets $(printf 'Id=%s ' $OLD)
aws ec2 terminate-instances --instance-ids $OLD
```

**Step 2. The launch template.** The heredoc writes `lt.json` with your security group ID and the
user data, which launch templates need encoded as Base64:

```bash
cat > lt.json <<EOF
{
  "ImageId": "resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64",
  "InstanceType": "t3.micro",
  "SecurityGroupIds": ["$API_SG"],
  "UserData": "$(base64 < user-data.sh | tr -d '\n')",
  "TagSpecifications": [{ "ResourceType": "instance",
    "Tags": [{ "Key": "Name", "Value": "cafe-api" }, { "Key": "Project", "Value": "cafe" }] }]
}
EOF
aws ec2 create-launch-template --launch-template-name cafe-api-lt \
  --launch-template-data file://lt.json \
  --tag-specifications 'ResourceType=launch-template,Tags=[{Key=Project,Value=cafe}]'
```

**Step 3. The Auto Scaling group**, registered with the target group, using ELB health checks and
a five-minute grace period:

```bash
aws autoscaling create-auto-scaling-group \
  --auto-scaling-group-name cafe-api-asg \
  --launch-template 'LaunchTemplateName=cafe-api-lt,Version=$Latest' \
  --min-size 2 --max-size 4 --desired-capacity 2 \
  --vpc-zone-identifier "$(echo $SUBNETS | tr ' ' ',')" \
  --target-group-arns "$TG" \
  --health-check-type ELB --health-check-grace-period 300 \
  --tags Key=Project,Value=cafe,PropagateAtLaunch=true
aws elbv2 wait target-in-service --target-group-arn "$TG"
```

`$Latest` is in single quotes so Bash doesn't treat it as a variable.

**Step 4. Scaling.** Keep CPU near 50%, and run three instances over lunch:

```json
// cafe-lb/cpu50.json
{
  "TargetValue": 50.0,
  "PredefinedMetricSpecification": {
    "PredefinedMetricType": "ASGAverageCPUUtilization"
  }
}
```

```bash
aws autoscaling put-scaling-policy --auto-scaling-group-name cafe-api-asg \
  --policy-name cpu-50 --policy-type TargetTrackingScaling \
  --target-tracking-configuration file://cpu50.json
aws autoscaling put-scheduled-update-group-action --auto-scaling-group-name cafe-api-asg \
  --scheduled-action-name lunch-start --recurrence "30 11 * * *" \
  --time-zone Europe/Dublin --min-size 3 --desired-capacity 3
aws autoscaling put-scheduled-update-group-action --auto-scaling-group-name cafe-api-asg \
  --scheduled-action-name lunch-end --recurrence "30 14 * * *" \
  --time-zone Europe/Dublin --min-size 2 --desired-capacity 2
```

**Step 5. Watch it heal.** Terminate one of the group's instances yourself, then watch the
activity history:

```bash
VICTIM=$(aws autoscaling describe-auto-scaling-groups \
  --auto-scaling-group-names cafe-api-asg \
  --query 'AutoScalingGroups[0].Instances[0].InstanceId' --output text)
aws ec2 terminate-instances --instance-ids "$VICTIM"
aws autoscaling describe-scaling-activities --auto-scaling-group-name cafe-api-asg \
  --max-items 3 --query 'Activities[].[StatusCode,Description]' --output table
```

Within a few minutes the history shows a new instance launching to get back to the desired
capacity of 2. Meanwhile, the ALB sends every request to the instance that's left.

**Step 6. Delete everything.** Deleting the group with `--force-delete` also terminates its
instances:

```bash
aws autoscaling delete-auto-scaling-group \
  --auto-scaling-group-name cafe-api-asg --force-delete
aws ec2 wait instance-terminated --filters Name=tag:Name,Values=cafe-api
aws ec2 delete-launch-template --launch-template-name cafe-api-lt
ALB=$(aws elbv2 describe-load-balancers --names cafe-alb \
  --query 'LoadBalancers[0].LoadBalancerArn' --output text)
aws elbv2 delete-load-balancer --load-balancer-arn "$ALB"
aws elbv2 wait load-balancers-deleted --load-balancer-arns "$ALB"
aws elbv2 delete-target-group --target-group-arn "$TG"
aws ec2 delete-security-group --group-id "$API_SG"
aws ec2 delete-security-group --group-name cafe-alb-sg
```

If a security group reports a dependency, wait a minute for the network interfaces to go and run
its line again. The Track 2 project (lesson 13.3) builds all of this again in the café's own VPC.

## Common mistakes

- **No grace period with ELB health checks.** From the CLI it's 0, so instances are replaced before
  Node.js is even installed, over and over.
- **EC2 health checks only.** The group then keeps instances whose app has crashed.
- **A maximum that's too high.** It's also your cost ceiling.
- **Editing the template and expecting running instances to change.** Start an instance refresh.
- **Terminating instances by hand to "clean up".** The group replaces them; delete the group.

## Recap

- A launch template is the recipe; an SSM parameter in it means each launch gets the latest image.
- The group keeps the desired capacity between the minimum and maximum, across two zones.
- ELB health checks plus a grace period replace instances whose app is unhealthy.
- Target tracking follows a metric; scheduled actions handle predictable rushes.
- An instance refresh rolls a template change out gradually.

**You now know how to let AWS keep the café's servers running.** Next, lesson 7.4 diagnoses the
moment every target turns unhealthy.
