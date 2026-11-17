---
slug: secrets-manager-vs-parameter-store
title: "Secrets Manager vs Parameter Store"
topic: production-architecture
kind: tool
summary: "Store secrets safely: automated password rotation in Secrets Manager vs hierarchical config in Parameter Store."
tags: ['secrets-manager', 'parameter-store', 'secrets', 'rotation']
related: ['aws-kms-and-envelope-encryption', 'defense-in-depth-on-aws', 'iam-roles-and-sts']
---

> **In one line:** Use Secrets Manager for automated credential rotation; use Parameter Store for low-cost hierarchical configuration.

## The idea
Modern cloud applications require externalized configuration parameters (database hosts, API URLs) and sensitive secrets (passwords, private API tokens). AWS provides two services under the Systems Manager umbrella to manage these values:

- **AWS Secrets Manager:**
  - Specifically designed for managing, retrieving, and **automatically rotating** database credentials, OAuth tokens, and API keys.
  - Features built-in, automated credential rotation for Amazon RDS, Aurora, and DocumentDB using pre-built Lambda functions.
  - Can generate random complex passwords and seamlessly rotate database credentials without application downtime.
  - Pricing: Charged per secret stored per month plus a fee per 10,000 API retrieval calls.
- **AWS Systems Manager Parameter Store:**
  - A secure, hierarchical storage service for configuration data management and secrets.
  - Supports three data types: `String`, `StringList`, and `SecureString` (encrypted at rest using an AWS KMS key).
  - Organizes parameters hierarchically using URL-style paths (e.g. `/prod/billing/database/port`).
  - Standard tier parameters are **completely free** to store and retrieve.

## See it
| Feature | AWS Secrets Manager | SSM Parameter Store (Standard) |
|---|---|---|
| Automated Rotation | Built-in native rotation (via Lambda) | Manual rotation (requires custom code) |
| Primary Use Case | Database passwords, API secret tokens | App configuration, flags, license keys |
| Cross-Account Sharing | Native cross-account sharing | Supported via Resource Access Manager |
| Cost | Paid ($0.40/secret/month + API calls) | **Free** for standard parameters |
| Integration with RDS | Direct integration in RDS console | Indirect |

```bash
# Store an encrypted database password in Secrets Manager
aws secretsmanager create-secret \
  --name "prod/app/db-credentials" \
  --secret-string '{"username":"dbadmin","password":"StrongSecretPassword2026!"}'

# Store a configuration flag in SSM Parameter Store
aws ssm put-parameter \
  --name "/prod/ecommerce/max-cart-items" \
  --value "50" \
  --type String
```

## Go deeper
Applications fetch secrets at runtime during container boot or cache them locally with a short Time-To-Live (TTL). When Secrets Manager rotates a database password, it creates a new password, updates the database user, and updates the secret value, ensuring zero downtime for client connection pools.

Continuous architectural health is evaluated using the AWS Well-Architected Tool directly in the management console. Organizations perform periodic milestones reviews against official AWS lens standards (such as the Serverless Lens, SaaS Lens, or Financial Services Lens), surfacing high-risk issues and generating actionable remediation plans to align with cloud-native best practices.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Hardcoding passwords in environment variables inside CloudFormation templates; use dynamic references to Secrets Manager.
- Calling SecretsManager:GetSecretValue on every single incoming HTTP request; cache secrets in memory with a short TTL.

## Remember
- Secrets Manager is optimized for database passwords and automated credential rotation.
- SSM Parameter Store is a hierarchical configuration store with free standard parameters.
- SecureString parameters in Parameter Store are automatically encrypted using AWS KMS keys.
