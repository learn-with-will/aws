---
slug: auto-scaling-groups
title: "Auto Scaling Groups"
topic: scaling-and-resilience
kind: technique
summary: "Maintain instance availability by defining min, max, and desired capacities across multiple AZs."
tags: ['asg', 'auto-scaling', 'launch-templates', 'resilience']
related: ['elastic-load-balancing', 'asg-scaling-policies', 'multi-az-resilience-patterns']
---

> **In one line:** Auto Scaling groups automatically provision and terminate EC2 instances to maintain desired capacity across AZs.

## The idea
An **EC2 Auto Scaling Group (ASG)** monitors your applications and automatically adjusts compute capacity to maintain steady, predictable performance at the lowest possible cost.

Core Auto Scaling capacities:
- **Minimum Capacity (Min):** The absolute floor of instances that will always run, even during periods of zero traffic.
- **Maximum Capacity (Max):** The upper ceiling of instances the ASG is permitted to launch, acting as a financial budget guardrail during traffic surges.
- **Desired Capacity:** The target number of active instances the ASG maintains right now. Scaling policies adjust this number up or down.

Key ASG capabilities:
- **Self-Healing / Fault Tolerance:** If an instance terminates unexpectedly or fails an ELB health check, the ASG automatically terminates the unhealthy instance and launches a replacement in the same AZ.
- **AZ Rebalancing:** The ASG distributes instances evenly across all configured Availability Zones. If an outage affects one AZ, the ASG automatically launches compensating instances in surviving zones.
- **Launch Templates:** Modern configuration blueprints specifying the AMI, instance type, security groups, IAM instance profile, and User Data script used when provisioning new instances.

## See it
```bash
# Create a Launch Template for the Auto Scaling group
aws ec2 create-launch-template \
  --launch-template-name "web-app-template" \
  --version-description "v1" \
  --launch-template-data '{"ImageId":"ami-0c55b159cbfafe1f0","InstanceType":"t4g.micro","SecurityGroupIds":["sg-web-id"]}'

# Create an Auto Scaling group spanning two private subnets
aws autoscaling create-auto-scaling-group \
  --auto-scaling-group-name "web-asg-production" \
  --launch-template "LaunchTemplateName=web-app-template,Version=1" \
  --min-size 2 \
  --max-size 10 \
  --desired-capacity 2 \
  --target-group-arns arn:aws:elasticloadbalancing:us-east-1:123456789012:targetgroup/web-targets/123 \
  --vpc-zone-identifier "subnet-private1a-id,subnet-private1b-id" \
  --health-check-type ELB \
  --health-check-grace-period 300
```

> **Tip:** Always balance Auto Scaling group instances across at least three Availability Zones to maintain quorum and capacity if a single AZ suffers an outage.

## Go deeper
By default, an ASG uses EC2 health checks (which only detect hardware hypervisor crashes). To detect application software deadlocks, configure `HealthCheckType=ELB`. The ASG then replaces instances whenever the load balancer's HTTP health check marks them unhealthy.

Resilience engineering on AWS incorporates Chaos Engineering practices supported by AWS Fault Injection Simulator (FIS). By intentionally injecting controlled stress—such as simulating sudden AZ power failures, network latency spikes, or database failovers—teams validate that automated health checks, load balancers, and auto-scaling groups recover without human intervention.

## Watch out
- Setting health check grace period too short; if your app takes 90 seconds to boot, a 30-second grace period triggers continuous reboot loops.
- Using legacy Launch Configurations; AWS has officially deprecated Launch Configurations in favor of versioned Launch Templates.

## Remember
- Auto Scaling groups maintain target instance counts across multiple Availability Zones.
- ASGs replace failed instances automatically to deliver self-healing application resilience.
- Launch Templates define the AMI, instance sizing, and bootstrapping script for auto-scaled nodes.
