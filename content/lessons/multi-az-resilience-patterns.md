---
slug: multi-az-resilience-patterns
title: "Multi-AZ Resilience Patterns"
topic: scaling-and-resilience
kind: pattern
summary: "Eliminate single points of failure by spreading workloads across independent Availability Zones."
tags: ['multi-az', 'architecture', 'resilience', 'redundancy']
related: ['ha-fault-tolerance-redundancy', 'auto-scaling-groups', 'rds-multi-az-vs-read-replicas']
---

> **In one line:** Multi-AZ architecture eliminates single points of failure by distributing application tiers across isolated data centers.

## The idea
A single data center failure must never take down an enterprise application. Deploying across multiple Availability Zones is the primary AWS resilience design pattern.

Core principles of Multi-AZ design:
- **No Single Point of Failure (SPOF):** Every layer of the application—edge, load balancing, compute, caching, and storage—must span at least two, and ideally three, independent AZs.
- **Active-Active Compute Tier:** Deploy stateless web and application servers behind an Application Load Balancer across multiple AZs. Traffic is distributed across all healthy zones concurrently.
- **Synchronous Storage Replication:** Relational databases utilize synchronous physical replication between the primary instance in AZ-A and a standby instance in AZ-B. Writes are acknowledged only after committing to both zones, ensuring zero data loss during failover.
- **Capacity Planning for AZ Loss (N+1 Design):** If your application requires 4 instances to handle peak load across 2 AZs, running exactly 2 instances per AZ leaves you vulnerable: losing one AZ cuts capacity by 50%, overloading surviving nodes. Running 3 instances per AZ (or spanning 3 AZs with 2 instances each) guarantees sufficient capacity if an entire AZ disappears.

## See it
```text
Multi-AZ Reference Architecture:
                 Internet
                    │
                    ▼
          [ Application Load Balancer ]
            ┌───────┴───────┐
   AZ-1 (us-east-1a)      AZ-2 (us-east-1b)
  ┌─────────────────┐    ┌─────────────────┐
  │ Public Subnet   │    │ Public Subnet   │
  │ [ NAT Gateway ] │    │ [ NAT Gateway ] │
  ├─────────────────┤    ├─────────────────┤
  │ Private Subnet  │    │ Private Subnet  │
  │ [ EC2 / App ]   │    │ [ EC2 / App ]   │
  ├─────────────────┤    ├─────────────────┤
  │ Database Subnet │    │ Database Subnet │
  │ [ RDS Primary ] ├───►│ [ RDS Standby ] │ (Sync Replication)
  └─────────────────┘    └─────────────────┘
```

> **Note:** S3, DynamoDB, SQS, and ALB automatically replicate data across at least 3 AZs by default with zero configuration required.

## Go deeper
Static stability is the gold standard of resilience engineering. A statically stable system continues operating normally without needing to create new resources during a disaster. If your instances already run in multiple AZs with spare headroom, surviving instances absorb the load immediately without waiting for auto-scaling groups to provision replacement virtual machines.

Resilience engineering on AWS incorporates Chaos Engineering practices supported by AWS Fault Injection Simulator (FIS). By intentionally injecting controlled stress—such as simulating sudden AZ power failures, network latency spikes, or database failovers—teams validate that automated health checks, load balancers, and auto-scaling groups recover without human intervention.

## Watch out
- Assuming that a single RDS instance deployed in one AZ is highly available; standalone RDS has zero AZ redundancy.
- Running inter-AZ chatty microservices without monitoring network latency and cross-AZ data transfer fees.

## Remember
- Multi-AZ architecture distributes every tier across physically isolated Availability Zones.
- Managed AWS services like S3, DynamoDB, and ALB provide built-in multi-AZ redundancy automatically.
- Design capacity so surviving AZs can fully sustain production traffic during an outage.
