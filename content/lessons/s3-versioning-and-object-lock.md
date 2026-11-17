---
slug: s3-versioning-and-object-lock
title: "S3 Versioning and Object Lock"
topic: storage-s3
kind: pattern
summary: "Protect data from accidental deletion with versioning and enforce immutable WORM with Object Lock."
tags: ['versioning', 'object-lock', 'worm', 'data-protection']
related: ['s3-buckets-and-objects', 's3-lifecycle-management', 's3-security-and-block-public-access']
---

> **In one line:** Versioning retains historical revisions of objects, while Object Lock enforces Write Once Read Many (WORM) immutability.

## The idea
Data loss often stems from human error—an engineer accidentally deletes a production bucket prefix or overwrites a configuration file. AWS provides two powerful mechanisms to ensure data permanence:

- **S3 Versioning:** Keeps multiple historical variants of an object in the same bucket.
  - When versioning is enabled, modifying an object creates a new version with a unique Version ID.
  - When you delete an object, S3 does not permanently erase it; it inserts a **Delete Marker**. Requesting the object returns a 404, but the underlying versions remain intact and can be restored by simply deleting the delete marker.
  - Once enabled on a bucket, Versioning **cannot be disabled**; it can only be suspended.
- **S3 Object Lock:** Enforces a **Write Once, Read Many (WORM)** model to prevent objects from being deleted or overwritten for a fixed retention period or indefinitely.
  - **Governance Mode:** Privileged users with specific IAM permissions (`s3:BypassGovernanceRetention`) can alter retention settings or delete objects.
  - **Compliance Mode:** Strictest protection. **Nobody**—including the AWS root user—can overwrite or delete the object until the retention period expires.

## See it
```bash
# Enable versioning on a bucket
aws s3api put-bucket-versioning \
  --bucket my-prod-analytics-data-2026 \
  --versioning-configuration Status=Enabled

# Upload a file, creating version 1
aws s3 cp app.json s3://my-prod-analytics-data-2026/app.json

# Overwrite the file, creating version 2
aws s3 cp app-v2.json s3://my-prod-analytics-data-2026/app.json

# List all versions and delete markers stored for this key
aws s3api list-object-versions \
  --bucket my-prod-analytics-data-2026 \
  --prefix app.json \
  --query "Versions[*].[VersionId,IsLatest,LastModified]" \
  --output table
```

> **Tip:** Pair S3 Versioning with **MFA Delete**. MFA Delete requires hardware MFA authentication code before any version can be permanently deleted or bucket versioning state changed.

## Go deeper
Object Lock requires S3 Versioning to be enabled at bucket creation. In addition to retention periods, Object Lock supports **Legal Holds**. A legal hold places an open-ended block on object deletion until explicitly removed by an authorized compliance officer.

Modern cloud storage architectures implement S3 Replication Time Control (S3 RTC) to satisfy stringent data protection SLAs. RTC guarantees that 99.99% of new objects replicated across Regions or accounts complete replication within 15 minutes, supported by detailed CloudWatch metrics tracking replication latency, byte counts, and pending operations.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Versioning stores every revision; overwriting a 1 GB file 10 times results in 10 GB of billed S3 storage unless lifecycle rules prune older versions.
- Compliance Mode Object Lock is legally binding; AWS Support cannot delete compliance-locked objects before retention expires under any circumstances.

## Remember
- S3 Versioning preserves historical object revisions and protects against accidental overwrites and deletes.
- Deleting a versioned object inserts a Delete Marker, which can be removed to restore the file.
- S3 Object Lock in Compliance Mode enforces immutable WORM storage that even the root user cannot delete.
