---
slug: ec2-instance-types
title: "EC2 Instance Families and Types"
topic: compute-ec2
kind: concept
summary: "Decode EC2 instance naming conventions across General Purpose, Compute, Memory, and Storage."
tags: ['instance-types', 'ec2', 'hardware', 'naming']
related: ['ec2-virtual-servers', 'amis-and-bootstrapping', 'ec2-pricing-models']
---

> **In one line:** EC2 instance families optimize hardware combinations of vCPU, RAM, storage, and networking for distinct workloads.

## The idea
AWS offers hundreds of instance types organized into distinct families tailored to specific architectural workloads. Choosing the right instance family prevents performance bottlenecks and eliminates overspending.

Understanding the EC2 naming syntax:
Consider the instance name **`c6i.2xlarge`**:
- **`c` (Instance Family):** Indicates the workload optimization. `c` = Compute Optimized, `m` or `t` = General Purpose, `r` = Memory Optimized, `i` = Storage Optimized, `g` = Accelerated Computing / GPU.
- **`6` (Generation):** The hardware generation. Higher numbers represent newer, faster, more power-efficient hardware.
- **`i` (Processor Architecture):** Indicates the CPU vendor. `i` = Intel, `a` = AMD, `g` = AWS Graviton (custom ARM-based processors offering up to 40% better price-performance).
- **`2xlarge` (Instance Size):** Represents the capacity scale. Sizes double in resources proportionally: `xlarge` has 4 vCPUs, `2xlarge` has 8 vCPUs, `4xlarge` has 16 vCPUs.

The `t` family (such as `t4g.micro` or `t3.small`) represents burstable performance instances. They provide a baseline level of CPU performance with the ability to burst above baseline when needed using accumulated CPU credits.

## See it
| Family | Prefix | Optimization | Typical Workloads |
|---|---|---|---|
| General Purpose | `t4g`, `m6i`, `m7g` | Balanced CPU, RAM, & networking | Web servers, dev environments, microservices |
| Compute Optimized | `c6i`, `c7g` | High ratio of compute to memory | Batch processing, video encoding, gaming servers |
| Memory Optimized | `r6i`, `r7g`, `x2iedn` | High RAM per vCPU core | In-memory caches (Redis), high-performance DBs |
| Storage Optimized | `i3en`, `d3` | High local NVMe storage and IOPS | NoSQL databases, data warehousing, Kafka |
| Accelerated Computing | `g5`, `p4d` | Dedicated GPU / machine learning silicon | Deep learning training, rendering, generative AI |

```bash
# List available instance types offering Graviton ARM processors in your Region
aws ec2 describe-instance-types \
  --filters "Name=processor-info.supported-architecture,Values=arm64" \
  --query "InstanceTypes[?contains(InstanceType, 't4g')].[InstanceType,VCpuInfo.DefaultVCpus,MemoryInfo.SizeInMiB]" \
  --output table
```

## Go deeper
AWS Graviton processors are custom 64-bit ARM-based chips engineered by AWS using the Nitro architecture. Graviton3 and Graviton4 instances consistently deliver 20% to 40% better price-performance compared to equivalent current-generation x86 processors for Linux workloads.

Production compute architectures increasingly leverage mixed instance Auto Scaling groups that dynamically blend On-Demand, Savings Plans, and diversified Spot instance pools across multiple Availability Zones. This strategy maximizes availability while lowering overall compute costs by up to 70%, with automated capacity rebalancing proactively replacing Spot instances prior to two-minute reclamation warnings.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Selecting an ARM-based instance (like Graviton t4g) requires container images and software packages compiled for arm64 rather than x86_64.
- Running burstable t-series instances at 100% sustained CPU exhausts credit balances, degrading instance performance unless unlimited mode is enabled.

## Remember
- EC2 instance types follow the family, generation, processor, and size naming convention (e.g. c6g.xlarge).
- Families are specialized for General Purpose, Compute, Memory, Storage, or GPU acceleration.
- AWS Graviton ARM-based processors provide significant cost and performance advantages over legacy x86.
