---
slug: asg-scaling-policies
title: "Target Tracking and Scaling Policies"
topic: scaling-and-resilience
kind: pattern
summary: "Automate capacity scaling using target tracking policies (CPU/request count), step, and scheduled scaling."
tags: ['scaling-policies', 'target-tracking', 'metrics', 'automation']
related: ['auto-scaling-groups', 'cloudwatch-alarms-and-notifications', 'elastic-load-balancing']
---

> **In one line:** Scaling policies adjust instance capacity dynamically using target tracking metrics like average CPU utilization.

## The idea
While an Auto Scaling group manages instance lifecycles, **Scaling Policies** dictate *when* and *by how much* the group scales:

- **Target Tracking Scaling (Recommended):** You specify a target metric value (like a home thermostat), and AWS automatically adds or removes instances to keep the metric at that target.
  - Examples: Maintain average CPU utilization at 60%, or maintain Application Load Balancer Request Count per Target at 1,000.
  - AWS automatically creates and manages the underlying CloudWatch alarms and scaling calculations.
- **Step Scaling:** Adjusts capacity in steps based on metric thresholds. For example: if CPU is between 60% and 75%, add 1 instance; if CPU exceeds 75%, add 3 instances immediately.
- **Simple Scaling:** Waits for a cooldown period after scaling before evaluating further alarms (older approach, largely superseded by step scaling).
- **Scheduled Scaling:** Adjusts capacity based on predictable calendar events. For example, scale up to 10 instances every weekday at 8:00 AM, and scale down to 2 instances at 6:00 PM.
- **Predictive Scaling:** Uses machine learning models to forecast traffic patterns and launch instances proactively before anticipated surges.

## See it
```json
{
  "TargetValue": 60.0,
  "PredefinedMetricSpecification": {
    "PredefinedMetricType": "ASGAverageCPUUtilization"
  },
  "ScaleOutCooldown": 60,
  "ScaleInCooldown": 300
}
```

```bash
# Attach a Target Tracking scaling policy maintaining 60% average CPU
aws autoscaling put-scaling-policy \
  --auto-scaling-group-name "web-asg-production" \
  --policy-name "cpu60-target-tracking" \
  --policy-type TargetTrackingScaling \
  --target-tracking-configuration file://target-tracking.json
```

> **Tip:** Use target tracking scaling policies on metric average CPU utilization or request count per target for smooth, predictable auto-scaling without oscillation.

## Go deeper
Scale-in cooldown periods protect against "flapping" (rapidly adding and removing instances in oscillation). Setting a longer scale-in cooldown (e.g. 300 seconds) ensures the system remains stable after a traffic spike before terminating instances.

Resilience engineering on AWS incorporates Chaos Engineering practices supported by AWS Fault Injection Simulator (FIS). By intentionally injecting controlled stress—such as simulating sudden AZ power failures, network latency spikes, or database failovers—teams validate that automated health checks, load balancers, and auto-scaling groups recover without human intervention.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Targeting 90% CPU utilization leaves no buffer for unexpected surges, causing dropped connections before new instances can boot.
- Scaling on non-standard metrics without testing can trigger runaway scaling events if telemetry streams fail.

## Remember
- Target Tracking scaling works like a thermostat, automatically keeping metrics at your desired target.
- Common target tracking metrics include average CPU utilization and ALB request count per target.
- Scale-in cooldowns prevent flapping by stabilizing capacity before terminating nodes.
