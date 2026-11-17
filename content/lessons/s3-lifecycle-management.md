---
slug: s3-lifecycle-management
title: "S3 Lifecycle Management"
topic: storage-s3
kind: technique
summary: "Automate object tiering to colder storage classes and schedule object expiration with rules."
tags: ['lifecycle-rules', 'automation', 'expiration', 's3']
related: ['s3-storage-classes', 's3-versioning-and-object-lock', 'cost-optimization-levers']
---

> **In one line:** S3 Lifecycle configurations automate transitioning objects to colder tiers and deleting expired data.

## The idea
Manually reviewing and moving aging files across storage classes is unscalable. **S3 Lifecycle Management** allows you to define declarative rules in JSON or the AWS Console to automate object lifecycle transitions.

A Lifecycle configuration consists of a set of rules containing:
- **Filter:** Targets specific objects by prefix (e.g. `logs/`), tags (e.g. `Environment=Dev`), or object size.
- **Transition Actions:** Defines when objects transition to another storage class. For example:
  - Move to `STANDARD_IA` after 30 days.
  - Move to `GLACIER` after 90 days.
  - Move to `DEEP_ARCHIVE` after 180 days.
- **Expiration Actions:** Defines when objects are permanently deleted. For example, expire application access logs after 365 days.
- **Noncurrent Version Actions:** In versioned buckets, distinct rules can transition or permanently delete older, superseded versions of objects while keeping current versions active.

## See it
```json
{
  "Rules": [
    {
      "ID": "ArchiveAndExpireLogs",
      "Status": "Enabled",
      "Filter": {
        "Prefix": "application-logs/"
      },
      "Transitions": [
        {
          "Days": 30,
          "StorageClass": "STANDARD_IA"
        },
        {
          "Days": 90,
          "StorageClass": "GLACIER"
        }
      ],
      "Expiration": {
        "Days": 365
      }
    }
  ]
}
```

```bash
# Apply the lifecycle configuration rule to your bucket
aws s3api put-bucket-lifecycle-configuration \
  --bucket my-prod-analytics-data-2026 \
  --lifecycle-configuration file://lifecycle.json
```

> **Tip:** Add a rule to abort incomplete multipart uploads after 7 days; uncompleted upload parts consume billable storage without being visible as standard objects.

## Go deeper
Lifecycle rules run as an asynchronous daily background process. There is no charge for the lifecycle evaluation itself. When an expiration rule triggers, the object becomes logically inaccessible immediately at the transition time, even if physical deletion completes shortly thereafter.

## Watch out
- Transitioning objects to Standard-IA before day 30 will fail; S3 requires objects to reside in Standard for at least 30 days prior to IA transition.
- Failing to clean up incomplete multipart uploads; configure an AbortIncompleteMultipartUpload rule to delete abandoned upload chunks automatically.

## Remember
- S3 Lifecycle rules automate transitioning objects to lower-cost storage classes based on age.
- Expiration actions permanently delete obsolete objects and expired logs automatically.
- Lifecycle rules can independently manage current versions, noncurrent versions, and incomplete uploads.
