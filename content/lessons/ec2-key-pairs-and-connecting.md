---
slug: ec2-key-pairs-and-connecting
title: "Key Pairs and Session Manager Access"
topic: compute-ec2
kind: technique
summary: "Secure instance access with SSH key pairs, EC2 Instance Connect, and SSM Session Manager."
tags: ['key-pairs', 'ssh', 'session-manager', 'ec2']
related: ['ec2-virtual-servers', 'amis-and-bootstrapping', 'ec2-instance-profiles-and-metadata']
---

> **In one line:** Connect to EC2 instances using SSH key pairs, browser-based Instance Connect, or agentless Systems Manager Session Manager.

## The idea
Managing Linux and Windows instances requires secure administrative access. AWS provides three primary mechanisms for connecting to running virtual servers:

1. **SSH Key Pairs (Traditional):** AWS uses public-key cryptography. When you generate a key pair, AWS stores the **public key** on the instance inside `~/.ssh/authorized_keys`. You download and retain the **private key** (`.pem` file). If you lose the private key, you permanently lose standard SSH access to the server.
2. **EC2 Instance Connect:** Allows connecting via SSH through a web browser in the AWS Console. AWS pushes a temporary one-time public key to instance metadata valid for only 60 seconds, eliminating local private key storage.
3. **AWS Systems Manager Session Manager (Modern Standard):** The most secure connection method. It connects through an installed SSM Agent over outbound HTTPS (port 443).
   - Requires **no open inbound ports** in your Security Group (port 22 can remain closed).
   - Requires **no public IP address** or bastion host.
   - All session keystrokes and commands are fully logged to Amazon CloudWatch and S3 for compliance auditing.

## See it
| Access Method | Inbound Port Required | Needs Public IP | Private Key Required | Audit Trail |
|---|---|---|---|---|
| Traditional SSH | Port 22 open to internet/VPN | Yes (or Bastion host) | Yes (`.pem` file) | Local auth.log only |
| EC2 Instance Connect | Port 22 open to AWS IP range | Yes | No (temporary key generated) | CloudTrail API event |
| SSM Session Manager | None (outbound port 443 only) | No (works in private subnet) | No (IAM authentication) | Complete CloudWatch session logs |

```bash
# Connect securely via AWS Systems Manager Session Manager from your local terminal
aws ssm start-session --target i-0123456789abcdef0

# Traditional SSH connection using a downloaded private key
chmod 400 my-key-pair.pem
ssh -i my-key-pair.pem ec2-user@203.0.113.25
```

## Go deeper
SSM Session Manager completely removes the need for SSH bastion hosts ("jump boxes") in public subnets. By attaching an IAM instance profile with the `AmazonSSMManagedInstanceCore` policy to your instances, engineers can securely shell into completely isolated private-subnet instances directly from the AWS Console.

Production compute architectures increasingly leverage mixed instance Auto Scaling groups that dynamically blend On-Demand, Savings Plans, and diversified Spot instance pools across multiple Availability Zones. This strategy maximizes availability while lowering overall compute costs by up to 70%, with automated capacity rebalancing proactively replacing Spot instances prior to two-minute reclamation warnings.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Leaving port 22 open to 0.0.0.0/0 invites automated brute-force password and vulnerability attacks across the public internet.
- Permissions on local private keys must be restricted (chmod 400 my-key.pem); open permissions will cause SSH clients to reject the key.

## Remember
- AWS stores the public key on the instance, while the customer must securely retain the private key file.
- AWS Systems Manager Session Manager enables secure shell access without opening inbound port 22.
- Session Manager logs all administrator terminal activity directly to CloudWatch Logs for security compliance.
