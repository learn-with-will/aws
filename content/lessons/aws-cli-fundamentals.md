---
slug: aws-cli-fundamentals
title: "AWS CLI Setup and Configuration"
topic: cloud-foundations
kind: tool
summary: "Configure the AWS CLI with credentials, default Regions, named profiles, and output formats."
tags: ['cli', 'configuration', 'profiles', 'bash']
related: ['aws-management-console-and-cloudshell', 'aws-sdks-and-programmatic-access', 'iam-roles-and-sts']
---

> **In one line:** The AWS CLI unifies service control into a scriptable command-line interface configured via local credentials.

## The idea
The **AWS Command Line Interface (AWS CLI)** is an open-source tool that enables full control of AWS services directly from your terminal and shell scripts. Every action performed in the web console corresponds directly to an underlying AWS CLI command and REST API call.

Basic configuration uses the interactive command:
```bash
aws configure
```
This prompts for four settings and stores them in your home directory:
- **AWS Access Key ID & Secret Access Key:** Long-term programmatic credentials (stored in `~/.aws/credentials`).
- **Default Region Name:** The Region targeted when the `--region` parameter is omitted (e.g. `us-east-1`, stored in `~/.aws/config`).
- **Default Output Format:** Formats API responses as `json` (default), `table`, `text`, or `yaml`.

Named profiles allow switching between multiple AWS accounts or roles seamlessly using `--profile <name>`. By setting the `AWS_PROFILE` environment variable, all subsequent terminal commands target that specific account profile automatically.

## See it
```bash
# Configure a named profile for staging
aws configure --profile staging
# AWS Access Key ID: AKIAIOSFODNN7EXAMPLE
# AWS Secret Access Key: wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
# Default region name: us-west-2
# Default output format: json

# Execute a command against the staging profile
aws ec2 describe-vpcs --profile staging --output table

# Set the active profile for your current terminal session
export AWS_PROFILE=staging
aws s3 ls
```

```text
~/.aws/credentials:
[default]
aws_access_key_id = AKIAIOSFODNN7DEFAULT
aws_secret_access_key = secretKeyDefaultExample123

[staging]
aws_access_key_id = AKIAIOSFODNN7STAGING
aws_secret_access_key = secretKeyStagingExample456
```

> **Tip:** Combine the `--query` flag with JMESPath syntax to filter AWS CLI responses server-side and extract only the exact resource IDs needed by scripts.

## Go deeper
The AWS CLI resolves credentials in a strict precedence hierarchy: command-line flags (`--profile`) override environment variables (`AWS_ACCESS_KEY_ID`), which override local credential files (`~/.aws/credentials`), which override EC2 instance profiles and container credentials. Understanding this precedence avoids subtle configuration bugs when debugging deployments.

When evaluating cloud adoption at scale, enterprise teams implement Landing Zones through AWS Control Tower. A well-architected multi-account structure establishes automated Guardrails, centralizes security logging into dedicated audit accounts, and isolates development, staging, and production environments across independent billing and failure domains to ensure compliance and operational safety.

## Watch out
- Never commit the ~/.aws directory or secret keys to version control systems like GitHub.
- Avoid running aws configure on shared or public workstations; use temporary STS credentials instead.

## Remember
- The AWS CLI allows complete, scriptable management of AWS services from your local terminal.
- Credentials and default settings are stored locally in ~/.aws/credentials and ~/.aws/config.
- Named profiles allow you to switch cleanly between multiple AWS accounts and IAM roles.
