---
slug: aws-management-console-and-cloudshell
title: "AWS Console and CloudShell"
topic: cloud-foundations
kind: tool
summary: "Navigate the web-based AWS Management Console and run pre-authenticated commands in CloudShell."
tags: ['console', 'cloudshell', 'cli', 'browser']
related: ['aws-cli-fundamentals', 'aws-sdks-and-programmatic-access', 'iam-identities']
---

> **In one line:** The AWS Console provides an interactive web interface, while CloudShell delivers a pre-authenticated browser shell.

## The idea
AWS provides two accessible browser-based entry points for managing cloud resources without installing local tools:

- **AWS Management Console:** A graphical web portal offering visual dashboards, resource creation wizards, and real-time status monitoring for all 200+ AWS services. It features a unified search bar (`Alt+S`), customizable widget dashboards, and an active Region selector dropdown.
- **AWS CloudShell:** A browser-based terminal available directly inside the console. CloudShell provisions a free Amazon Linux environment pre-configured with the AWS CLI, Python, Node.js, Git, and Docker.
- Because CloudShell inherits the credentials of your active console session, you can run AWS CLI commands immediately without generating access keys or managing local configuration files.
- Each Region's CloudShell session includes 1 GB of persistent home directory storage.

CloudShell is especially valuable for quick administrative investigations, ad-hoc API testing, and learning CLI syntax on devices where installing local command-line tools is restricted.

## See it
```bash
# Run directly inside AWS CloudShell without any local credentials setup:
# Check the current caller identity and pre-authenticated session role
aws sts get-caller-identity

# Check installed CLI tools in the CloudShell environment
python3 --version
git --version
docker --version

# View files saved in your persistent home directory
ls -la $HOME
```

> **Note:** CloudShell sessions terminate after 20–30 minutes of inactivity. Any files stored outside your `$HOME` directory are discarded when the container refreshes.

| Tool | Interface | Credential Management | Best For |
|---|---|---|---|
| Management Console | Graphical Web UI | Handled via web sign-in session | Exploration, visual dashboards, wizards |
| AWS CloudShell | In-browser Linux Shell | Automatically inherited from console | Quick CLI scripts, ad-hoc API testing |
| Local AWS CLI | Local Desktop Terminal | Managed via ~/.aws/credentials | Daily development, CI/CD pipelines |

## Go deeper
CloudShell runs inside an isolated AWS-managed VPC with direct access to the public internet. However, by default, CloudShell cannot access private IP addresses inside your custom VPCs unless configured with an optional VPC network interface connection.

When evaluating cloud adoption at scale, enterprise teams implement Landing Zones through AWS Control Tower. A well-architected multi-account structure establishes automated Guardrails, centralizes security logging into dedicated audit accounts, and isolates development, staging, and production environments across independent billing and failure domains to ensure compliance and operational safety.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- CloudShell persistent storage is capped at 1 GB per Region; do not use it for large database dumps or heavy disk builds.
- Relying solely on console wizards can lead to unrepeatable infrastructure; transition to CLI or IaC for production workloads.

## Remember
- The AWS Management Console provides an interactive graphical interface for all services.
- AWS CloudShell provides a free, pre-authenticated Linux terminal directly in your browser.
- CloudShell includes 1 GB of persistent storage in the home directory and comes pre-loaded with the AWS CLI.
