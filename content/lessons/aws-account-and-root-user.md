---
slug: aws-account-and-root-user
title: "AWS Accounts and Root User Security"
topic: cloud-foundations
kind: pitfall
summary: "Protect the AWS root account by enabling MFA, locking root credentials, and using IAM users."
tags: ['root-user', 'security', 'mfa', 'credentials']
related: ['iam-identities', 'aws-free-tier', 'aws-budgets-and-billing-alarms']
---

> **In one line:** The AWS root user has unrestricted superuser access and must be locked with MFA, never used for daily tasks.

## The idea
When you first create an AWS account, you establish an identity called the **Root User**. The root user is accessed using the account's sign-in email address and password. It possesses complete, unrestricted administrative access to every resource, billing record, and security configuration in the account.

Because the root user's permissions cannot be restricted by IAM policies, compromising this identity gives attackers full control to steal data, delete backups, or provision thousands of expensive instances.

Essential root user hardening checklist:
- **Enable Multi-Factor Authentication (MFA):** Require a hardware security key (FIDO/YubiKey) or authenticator app.
- **Never generate access keys:** Do not create programmatic access key IDs and secret keys for the root user. If they exist, delete them immediately.
- **Create an IAM admin user for daily work:** Use IAM Identity Center or administrative IAM roles for everyday operations.
- **Lock the root password in a vault:** Store the credentials securely and use root only for rare account-level tasks (such as changing account support plans or closing the account).

## See it
```bash
# Verify that the root user has no active programmatic access keys
aws iam get-account-summary \
  --query "SummaryMap.AccountAccessKeysPresent"

# A return value of 0 confirms root access keys are safely deleted:
# 0

# Check that account password policy requires robust password length
aws iam get-account-password-policy \
  --query "PasswordPolicy.[MinimumPasswordLength,RequireSymbols,RequireNumbers]" \
  --output table
```

> **Watch out:** Never commit AWS credentials to a Git repository. Automated scrapers actively scan public commits within seconds to hijack accounts for unauthorized cryptocurrency mining.

| Identity Type | Sign-in Method | Permissions | Recommended Use |
|---|---|---|---|
| Root User | Email + Password + MFA | Unrestricted superuser | Account setup, changing support plans, closing account |
| IAM Admin Role | Identity Center / SSO | Granular administrative policy | Daily infrastructure management |
| Machine Role | Instance Profile / STS | Least privilege temporary token | Applications running on EC2 or Lambda |

## Go deeper
Certain tasks can only be performed by the root user: changing account settings (name, email, root password), closing the account, registering as a seller in AWS Marketplace, and restoring IAM user permissions if all admin access is accidentally locked out. Store the root MFA device securely in a corporate safe.

When evaluating cloud adoption at scale, enterprise teams implement Landing Zones through AWS Control Tower. A well-architected multi-account structure establishes automated Guardrails, centralizes security logging into dedicated audit accounts, and isolates development, staging, and production environments across independent billing and failure domains to ensure compliance and operational safety.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Never generate or download access keys for the root account; use IAM roles for all CLI and code operations.
- Signing into the console with root for regular engineering tasks violates basic security compliance standards.

## Remember
- The root user has unrestricted superuser authority and cannot be restricted by IAM policies.
- Multi-Factor Authentication (MFA) must be enabled on the root account immediately upon creation.
- Perform all daily administrative and engineering tasks using dedicated IAM roles and identities.
