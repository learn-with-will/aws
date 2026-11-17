---
slug: amis-and-bootstrapping
title: "AMIs and User Data Bootstrapping"
topic: compute-ec2
kind: technique
summary: "Package golden images with AMIs and automate instance initialization using user data shell scripts."
tags: ['ami', 'user-data', 'bootstrapping', 'automation']
related: ['ec2-virtual-servers', 'ec2-instance-types', 'ec2-key-pairs-and-connecting']
---

> **In one line:** AMIs provide pre-packaged machine templates, while User Data scripts automate configuration on first boot.

## The idea
Launching compute instances repeatedly and predictably requires automated configuration management. AWS provides two complementary approaches: **Amazon Machine Images (AMIs)** and **User Data Bootstrapping**.

- **Amazon Machine Image (AMI):** A packaged virtual appliance containing the boot volume image (operating system, installed packages, and runtime configurations). AWS provides official Quick Start AMIs (Amazon Linux 2023, Ubuntu, Red Hat, Windows Server). You can customize an existing instance and capture it as a **Custom AMI** (often called a "Golden Image") to speed up future provisioning.
- **User Data Scripts:** A shell script or cloud-init configuration passed to an instance at launch time. The instance executes user data with root privileges **only once during the initial boot cycle**.
- Bootstrapping scripts typically install software updates, clone Git repositories, configure environment variables, and start background services.

Combining a lightly customized base AMI with User Data bootstrapping strikes an optimal balance between fast instance boot times and operational flexibility.

## See it
```bash
# Create a user data shell script to install and launch an Nginx web server
cat << 'EOF' > user-data.sh
#!/bin/bash
dnf update -y
dnf install -y nginx
systemctl enable nginx
systemctl start nginx
echo "<h1>Hello from AWS EC2 Instance $(hostname -f)</h1>" > /usr/share/nginx/html/index.html
EOF

# Launch an EC2 instance passing the user data script
aws ec2 run-instances \
  --image-id ami-0c55b159cbfafe1f0 \
  --instance-type t4g.micro \
  --user-data file://user-data.sh \
  --security-group-ids sg-0123456789abcdef0
```

> **Tip:** You can inspect an instance's execution log for user data scripts by checking `/var/log/cloud-init-output.log` directly on the virtual machine via SSH or Session Manager.

## Go deeper
The AWS Marketplace offers thousands of commercial AMIs published by verified software vendors (such as Cisco, Fortinet, and WordPress). These AMIs come pre-installed with licensed enterprise software, billed hourly through your unified AWS invoice.

Production compute architectures increasingly leverage mixed instance Auto Scaling groups that dynamically blend On-Demand, Savings Plans, and diversified Spot instance pools across multiple Availability Zones. This strategy maximizes availability while lowering overall compute costs by up to 70%, with automated capacity rebalancing proactively replacing Spot instances prior to two-minute reclamation warnings.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- User data scripts run only during the very first boot; rebooting or stopping and starting an instance does not re-trigger user data execution.
- Hardcoding private database credentials or API keys directly inside user data scripts exposes secrets to anyone with ec2:DescribeInstances permissions.

## Remember
- An AMI provides the initial operating system and pre-packaged software disk template.
- User Data scripts automate package installation and service startup on the initial boot.
- Execution logs for user data scripts are recorded in /var/log/cloud-init-output.log.
