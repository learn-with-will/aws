---
slug: ec2-virtual-servers
title: "Amazon EC2 Virtual Servers"
topic: compute-ec2
kind: concept
summary: "Provision resizable on-demand compute capacity using Amazon Elastic Compute Cloud (EC2)."
tags: ['ec2', 'compute', 'virtual-servers', 'iaas']
related: ['ec2-instance-types', 'amis-and-bootstrapping', 'ec2-pricing-models']
---

> **In one line:** Amazon EC2 provides resizable virtual servers on demand with complete operating system control.

## The idea
**Amazon Elastic Compute Cloud (Amazon EC2)** is the central compute service of AWS. It allows developers and enterprises to launch virtual servers—termed **EC2 Instances**—in minutes, scaling capacity dynamically as traffic fluctuates.

When launching an EC2 instance, you assemble four fundamental building blocks:
- **AMI (Amazon Machine Image):** The template containing the operating system, application server, and initial software.
- **Instance Type:** The hardware sizing profile defining CPU cores, RAM, network bandwidth, and graphics hardware.
- **Storage Volume:** Typically network-attached Amazon Elastic Block Store (EBS) volumes acting as the root disk drive.
- **Security Group:** A stateful virtual firewall controlling permitted inbound and outbound network traffic.

EC2 instances transition through distinct lifecycle states: `pending`, `running`, `stopping`, `stopped`, `shutting-down`, and `terminated`. In the `stopped` state, virtual CPU and RAM billing immediately halts, though attached EBS root volumes continue to incur standard storage charges until the instance is terminated.

Under the AWS Nitro System, dedicated hardware cards offload virtualization, storage, and networking tasks from the main CPU, providing near bare-metal performance and enhanced security isolation for guest instances.

## See it
```bash
# Launch a basic Amazon Linux 2023 t4g.micro instance in your default VPC
aws ec2 run-instances \
  --image-id ami-0c55b159cbfafe1f0 \
  --instance-type t4g.micro \
  --key-name my-dev-key \
  --security-group-ids sg-0123456789abcdef0 \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=WebServer-01}]'

# Query active instances and display their current operational state
aws ec2 describe-instances \
  --filters "Name=instance-state-name,Values=running" \
  --query "Reservations[*].Instances[*].[InstanceId,InstanceType,PublicIpAddress,State.Name]" \
  --output table
```

> **Note:** Stopping an instance allows you to modify its instance type (e.g. scale from t4g.micro up to c6g.xlarge) before starting it again, enabling vertical scaling with minimal downtime.

## Go deeper
The AWS Nitro System is the underlying platform for all modern EC2 instances. By offloading hypervisor management, VPC networking (ENA), and local EBS encryption to dedicated hardware Nitro cards, practically 100% of host CPU and memory is delivered directly to guest instances.

Production compute architectures increasingly leverage mixed instance Auto Scaling groups that dynamically blend On-Demand, Savings Plans, and diversified Spot instance pools across multiple Availability Zones. This strategy maximizes availability while lowering overall compute costs by up to 70%, with automated capacity rebalancing proactively replacing Spot instances prior to two-minute reclamation warnings.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Forgetting to terminate test instances; stopped instances preserve EBS root disks that continue accruing storage charges.
- Rebooting an instance keeps the same public IP, but stopping and starting an instance assigns a brand new public IP unless an Elastic IP is associated.

## Remember
- Amazon EC2 provides scalable, resizable virtual servers in the cloud with full OS control.
- Launching an instance requires choosing an AMI, instance type, storage volume, and security group.
- Stopping an instance halts compute billing but attached EBS volumes continue accruing storage fees.
