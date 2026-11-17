---
slug: s3-basic-operations-cli
title: "S3 Operations with the AWS CLI"
topic: storage-s3
kind: tool
summary: "Perform high-level bucket operations, file uploads, synchronization, and recursive downloads."
tags: ['s3-cli', 'sync', 'cp', 'bash']
related: ['s3-buckets-and-objects', 'aws-cli-fundamentals', 's3-lifecycle-management']
---

> **In one line:** The AWS CLI provides high-level s3 commands for copying, syncing, and managing files seamlessly.

## The idea
The AWS CLI includes two distinct command sets for managing Amazon S3:
1. **Low-level API commands (`aws s3api`):** Maps 1:1 directly to the underlying REST API operations (e.g. `create-bucket`, `put-bucket-policy`, `get-object-acl`).
2. **High-level file operations (`aws s3`):** Provides intuitive, Unix-style commands designed for managing files, directories, and synchronization efficiently.

The `aws s3` command suite automatically handles multi-threaded uploads, parallel downloads, and transparent multipart chunking for large files.

Key commands include:
- **`aws s3 mb`:** Make Bucket (`aws s3 mb s3://bucket-name`).
- **`aws s3 ls`:** List buckets or list keys within a bucket prefix.
- **`aws s3 cp`:** Copy local files to S3, S3 to local, or S3 to S3.
- **`aws s3 sync`:** Recursively copies new and modified files between a local directory and an S3 bucket prefix by comparing file sizes and modification timestamps.
- **`aws s3 rb`:** Remove Bucket (`--force` deletes all objects before removing the bucket).

## See it
```bash
# Create a new bucket in a specific region
aws s3 mb s3://company-assets-prod-2026 --region us-east-1

# Copy a single file with custom storage class and content-type
aws s3 cp image.png s3://company-assets-prod-2026/images/ \
  --storage-class INTELLIGENT_TIERING \
  --content-type "image/png"

# Synchronize an entire build folder, deleting files in S3 that no longer exist locally
aws s3 sync ./dist/ s3://company-assets-prod-2026/site/ --delete

# Delete an object
aws s3 rm s3://company-assets-prod-2026/images/old-banner.png
```

> **Tip:** Use `--dryrun` with `aws s3 sync` to preview which files will be copied or deleted before executing destructive synchronization operations.

## Go deeper
The AWS CLI uses configurable transfer parameters. In `~/.aws/config`, you can adjust `max_concurrent_requests` (default 10) and `multipart_chunksize` (default 8 MB) to saturate high-bandwidth network connections when ingesting large datasets into S3.

Modern cloud storage architectures implement S3 Replication Time Control (S3 RTC) to satisfy stringent data protection SLAs. RTC guarantees that 99.99% of new objects replicated across Regions or accounts complete replication within 15 minutes, supported by detailed CloudWatch metrics tracking replication latency, byte counts, and pending operations.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Running aws s3 sync with the --delete flag without --dryrun can permanently wipe remote files if the local directory is empty.
- S3 copy operations between Regions incur outbound data transfer fees; copy operations within the same Region are free.

## Remember
- High-level aws s3 commands provide intuitive file operations like cp, sync, ls, and rm.
- The sync command inspects sizes and modification timestamps to upload only changed files.
- Always test destructive sync commands using the --dryrun flag first.
