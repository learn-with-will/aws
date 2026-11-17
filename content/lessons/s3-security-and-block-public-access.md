---
slug: s3-security-and-block-public-access
title: "S3 Security and Block Public Access"
topic: storage-s3
kind: pitfall
summary: "Prevent data exposure with default private buckets, Block Public Access, and default SSE-S3 encryption."
tags: ['block-public-access', 'encryption', 's3-security', 'sse-s3']
related: ['s3-buckets-and-objects', 's3-bucket-policies-and-cors', 'aws-kms-and-envelope-encryption']
---

> **In one line:** New S3 buckets are private by default, protected by Block Public Access and server-side encryption.

## The idea
Accidental public exposure of S3 buckets has historically caused high-profile corporate data leaks. Modern AWS defaults are aggressively secure to prevent misconfigurations:

- **Private by Default:** All newly created S3 buckets and objects are completely private. Only the explicit AWS account owner has access unless permissions are deliberately granted.
- **S3 Block Public Access:** A centralized security control enabled **ON by default** on all new buckets and accounts. It acts as an account-level and bucket-level guardrail, overriding and blocking any Access Control Lists (ACLs) or bucket policies that attempt to grant public internet access.
- **Default Server-Side Encryption (SSE-S3):** All new objects uploaded to Amazon S3 are automatically encrypted at rest using 256-bit Advanced Encryption Standard (AES-256) with AWS-managed keys (SSE-S3) at zero additional cost.
- **Access Control Lists (ACLs) Disabled by Default:** Modern S3 disables legacy ACLs, designating the bucket owner as the sole owner of all objects and enforcing IAM and bucket policies as the exclusive access control mechanism.

## See it
```bash
# Verify that S3 Block Public Access is active on your bucket
aws s3api get-public-access-block --bucket my-prod-analytics-data-2026

# The output confirms all 4 public access blocks are strictly enforced:
# {
#     "PublicAccessBlockConfiguration": {
#         "BlockPublicAcls": true,
#         "IgnorePublicAcls": true,
#         "BlockPublicPolicy": true,
#         "RestrictPublicBuckets": true
#     }
# }

# Verify default server-side encryption is active (SSE-S3 AES256)
aws s3api get-bucket-encryption --bucket my-prod-analytics-data-2026
```

> **Tip:** Leave S3 Block Public Access enabled at the AWS account level as a centralized perimeter defense against accidental public data leaks.

## Go deeper
S3 supports three encryption at rest options: 1) **SSE-S3:** Keys managed by S3 (default), 2) **SSE-KMS:** Keys managed by AWS Key Management Service, offering audit trails and separate access policies, 3) **SSE-C:** Keys provided and managed by the customer. In addition, all data in transit is encrypted using TLS/HTTPS endpoints.

Modern cloud storage architectures implement S3 Replication Time Control (S3 RTC) to satisfy stringent data protection SLAs. RTC guarantees that 99.99% of new objects replicated across Regions or accounts complete replication within 15 minutes, supported by detailed CloudWatch metrics tracking replication latency, byte counts, and pending operations.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Disabling Block Public Access on a bucket exposes internal data if a wildcard bucket policy is accidentally applied.
- SSE-KMS encryption generates KMS API calls; high-throughput workloads may incur KMS request charges without S3 Bucket Keys enabled.

## Remember
- New S3 buckets are strictly private by default with Block Public Access enabled.
- All newly uploaded S3 objects are automatically encrypted at rest using SSE-S3 (AES-256).
- Block Public Access overrides bucket policies to prevent accidental internet exposure.
