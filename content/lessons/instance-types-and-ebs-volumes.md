---
slug: instance-types-and-ebs-volumes
title: "Instance types and EBS volumes"
topic: amazon-ec2
kind: concept
summary: "Read a name like t4g.micro, pick a family and processor, understand CPU credits, and choose disks: EBS volumes, snapshots, your own AMIs and instance store."
goal: "Decode instance type names, explain burstable credits and Graviton vs. x86, compare EBS volume types, use snapshots and AMIs, and say what instance store loses."
requires: [ec2-instances]
api: ["aws ec2 describe-instance-types", "aws ec2 create-snapshot", "aws ec2 create-image"]
aliases: [ec2-instance-types, ebs-vs-instance-store, ebs-volume-types-and-snapshots]
tags: [ec2, instance-types, graviton, ebs, snapshots, ami]
related: [ec2-instances, ec2-costs, storage-on-aws, backups-and-recovery-objectives]
---
## Why you need it

> **Key idea:** the **instance type** decides the CPU and memory; the **volumes** decide where the data lives and whether it survives.

Lesson 6.2 launched the café API on a `t3.micro` and moved on. That one name chose the processor,
the number of virtual CPUs, the memory and the network speed. The instance also got a disk, without
you asking. Both choices matter as soon as the café grows: a busy lunchtime needs more CPU, and the
order database (chapter 10) needs a disk that doesn't lose data.

## Reading an instance type

> **Key idea:** a type name is **series**, **generation**, **options**, then **size** after the dot.

EC2's naming convention splits `t4g.micro` like this:

| Part | In `t4g.micro` | Meaning |
|---|---|---|
| Series | `t` | Burstable performance |
| Generation | `4` | Higher is newer |
| Options | `g` | AWS Graviton processor |
| Size | `micro` | After the dot: `nano`, `micro`, `small`, … `xlarge`, `2xlarge` |

Other option letters you'll meet: `a` for AMD processors, `i` for Intel, `d` for instance store
disks, `n` for faster networking, `flex` for flex instances. `t3` has no processor letter; it's an
Intel type. Within a family, a bigger size means more CPU, memory or both, and a higher price.

The series letter groups types into **families** by what they're good at:

| Series | Optimized for | Café example |
|---|---|---|
| `t`, `m` | General purpose | The API |
| `c` | Compute | Resizing many menu photos |
| `r`, `x` | Memory | A large in-memory cache |
| `i`, `d` | Storage | A self-managed database on local disks |
| `p`, `g`, `trn`, `inf` | Accelerated (GPUs, AWS chips) | Machine learning |

To see what a type offers, ask EC2:

```bash
aws ec2 describe-instance-types \
  --instance-types t3.micro t4g.micro \
  --query 'InstanceTypes[].[InstanceType,VCpuInfo.DefaultVCpus,MemoryInfo.SizeInMiB,ProcessorInfo.SupportedArchitectures[0]]' \
  --output table
```

## Burstable instances

> **Key idea:** **T** instances earn **CPU credits** while quiet and spend them to **burst**.

Most small web servers are idle most of the time, with short busy spells. The **T** family is
built for that: each T instance has a **baseline** CPU level. Below the baseline it earns **CPU
credits**; above it, it spends them. How it behaves when the credits run out depends on its mode:

- **Standard mode**: the instance drops back to the baseline until it earns more credits.
- **Unlimited mode**: it keeps bursting with *surplus* credits. If its average CPU over 24 hours
  stays above the baseline, the extra is charged at a flat rate per vCPU-hour.

T3, T3a, T4g, T8i and T9g instances launch in **unlimited** mode by default. That's good for the
café's lunch rush, but an instance stuck at 100% CPU all day costs more than a non-burstable
`m` type of the same size. Watch the `CPUUtilization` metric (lesson 17.1).

## Graviton or x86

> **Key idea:** **Graviton** is AWS's own **Arm** processor; it needs an **arm64** image.

Instance types with `g` in their options run on **AWS Graviton**, Arm-based processors that AWS
designs. AWS recommends them for price-performance when your software runs on Arm; Intel and AMD
types (`x86_64`) remain the choice for software built only for x86.

The café's API is plain Node.js, which runs on both. To switch, change two things together: the
image (`al2023-ami-kernel-default-arm64` instead of `…-x86_64`, lesson 6.2) and the type
(`t4g.micro` instead of `t3.micro`). Mixing them fails at launch.

## EBS volumes

> **Key idea:** an **EBS volume** is a network disk in **one Availability Zone** that lives on when the instance stops.

The disk lesson 6.2's instance booted from is an **Amazon EBS** (Elastic Block Store) volume, the
**root volume**. You can attach more **data volumes**. An EBS volume:

- lives in **one Availability Zone**, and can attach only to instances in that zone;
- keeps its data when the instance stops;
- can grow, or change type, while in use.

The volume types differ in what they're tuned for:

| Type | Kind | Use |
|---|---|---|
| `gp3` | General Purpose SSD | Boot volumes, most workloads |
| `io2` | Provisioned IOPS SSD | Databases that need steady, fast I/O |
| `st1` | Throughput Optimized HDD | Large sequential reads, such as logs |
| `sc1` | Cold HDD | Rarely read data, lowest cost |

The HDD types can't be boot volumes. AWS has also added **Adaptive** SSD types (`gp3a`, `io2a`)
that charge only for the data stored, and **Multi-AZ** `gp3` and `io2` volumes that copy every
write to a second zone. For the café, `gp3` is the right default.

What happens at termination depends on each volume's **DeleteOnTermination** setting. A root
volume attached at launch is deleted with the instance by default; a volume you attach later is
kept, and keeps costing money.

## Snapshots and AMIs

> **Key idea:** a **snapshot** is an incremental backup of a volume; an **AMI** is snapshots plus launch settings.

An **EBS snapshot** is a point-in-time copy of a volume. Snapshots are **incremental**: each
one saves only the blocks that changed since the one before. Snapshots are stored in Amazon S3 behind the scenes,
copied across the Region's zones, and can be restored to a new volume in any zone of the Region.
AWS doesn't take them for you: lesson 23.2 schedules them.

```bash
aws ec2 create-snapshot \
  --volume-id "$VOL" \
  --description "cafe-api root before upgrade" \
  --tag-specifications 'ResourceType=snapshot,Tags=[{Key=Project,Value=cafe}]'
```

An **AMI** (Amazon Machine Image) is what lesson 6.2 launched from. You can make your own from a
configured instance; by default EC2 reboots the instance first so that everything is written to
disk:

```bash
aws ec2 create-image --instance-id "$ID" --name cafe-api-2026-12
```

A **golden image** with Node.js already installed starts faster than user data that installs it
on every boot. The trade-off: you must rebuild the image to patch it.

## Instance store

> **Key idea:** **instance store** is fast local disk that's **erased** when the instance stops.

Some types (those with `d` in their options, and the storage-optimized families) include
**instance store** volumes: disks physically attached to the host computer, at no extra charge.
The data survives a reboot, but it's erased when the instance stops, hibernates or terminates. Use
it for caches and scratch files, never for orders.

> **You might think:** "My data is on the instance's disk, so it's safe while the instance exists."
>
> **Actually:** on EBS it survives a stop, but only a snapshot protects it from deletion or a bad
> change. On instance store it doesn't even survive a stop.

## Common mistakes

- **An `arm64` image with an x86 type**, or the other way round.
- **A T instance at 100% CPU all day.** In unlimited mode, it costs more than an `m` type.
- **Instance store for data you need to keep.**
- **No snapshots.** EBS keeps data across stops, but nothing backs it up for you.
- **Forgotten data volumes** after terminating an instance; they keep costing money.

## Recap

- `t4g.micro` = series `t`, generation `4`, option `g` (Graviton), size `micro`.
- T instances earn and spend CPU credits; the newer ones launch in unlimited mode by default.
- Graviton (Arm) types need `arm64` images; x86 types need `x86_64` images.
- EBS volumes live in one zone and survive stops; `gp3` is the general default.
- Snapshots are incremental backups; AMIs are what you launch from, and you can build your own.
- Instance store is free and fast, and loses its data when the instance stops.

**You now know how to size an instance and where its data lives.** Next, lesson 6.4 looks at what
EC2 costs and how to pay less.
