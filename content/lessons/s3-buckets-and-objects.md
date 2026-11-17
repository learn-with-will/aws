---
slug: s3-buckets-and-objects
title: "Amazon S3 Buckets and Objects"
topic: storage-s3
kind: concept
summary: "Store flat unstructured data in globally named S3 buckets containing objects up to 5 TB."
tags: ['s3', 'buckets', 'objects', 'storage']
related: ['s3-durability-and-consistency', 's3-security-and-block-public-access', 's3-storage-classes']
---

> **In one line:** Amazon S3 is an object store holding unlimited data in globally named buckets with individual objects up to 5 TB.

## The idea
**Amazon Simple Storage Service (Amazon S3)** is AWS's managed object storage service. Unlike block storage (EBS) or file storage (EFS), S3 stores data as **objects** inside logical containers called **buckets**.

Core S3 architectural principles:
- **Object Storage vs File Systems:** S3 does not use a traditional hierarchical directory tree with inodes and locks. Instead, S3 is a flat namespace. Slashes in object names (e.g. `images/2026/banner.png`) are simply string characters forming the object **Key**, though the AWS Console renders them as virtual folders for convenience.
- **Buckets:** Top-level containers for data. Bucket names are **globally unique across all AWS accounts worldwide** and must conform to DNS naming conventions (3–63 lowercase characters, numbers, and hyphens).
- **Objects:** An object consists of the file data (the value), a unique key (the name), system metadata (content-type, size, last-modified), user-defined metadata, and a version ID.
- **Scalability:** A single S3 bucket can store an unlimited number of objects and petabytes of data. Individual objects can range from 0 bytes up to a maximum of **5 Terabytes (TB)**. Any upload larger than 100 MB should use multipart upload.

## See it
```bash
# Create an S3 bucket in us-east-1 (bucket names must be globally unique!)
aws s3 mb s3://my-prod-analytics-data-2026

# Upload an object with metadata and check headers
aws s3 cp report.pdf s3://my-prod-analytics-data-2026/reports/q1.pdf \
  --metadata "author=analytics-team,classification=internal"

# Inspect object metadata and size
aws s3api head-object \
  --bucket my-prod-analytics-data-2026 \
  --key reports/q1.pdf
```

> **Note:** S3 object URLs follow the format `https://<bucket-name>.s3.<region>.amazonaws.com/<key>` or the virtual-hosted style `https://<bucket-name>.s3.amazonaws.com/<key>`.

| Storage Paradigm | Service | Organization Unit | Max Size | Best For |
|---|---|---|---|---|
| Object Storage | Amazon S3 | Flat bucket + Object Key | 5 TB per object | Media, backups, web assets, data lakes |
| Block Storage | Amazon EBS | Raw sectors/volumes | 64 TB per volume | OS boot drives, relational DB storage |
| File Storage | Amazon EFS | POSIX directory tree | Petabytes (elastic) | Shared Linux filesystems, NFS mounts |

## Go deeper
When uploading objects larger than 100 megabytes, AWS recommends **Multipart Upload**. Multipart upload breaks large files into independent chunks uploaded concurrently in parallel. If a single part fails due to a network glitch, only that specific part needs to be retransmitted, preventing failed multi-gigabyte uploads.

Modern cloud storage architectures implement S3 Replication Time Control (S3 RTC) to satisfy stringent data protection SLAs. RTC guarantees that 99.99% of new objects replicated across Regions or accounts complete replication within 15 minutes, supported by detailed CloudWatch metrics tracking replication latency, byte counts, and pending operations.

## Watch out
- Single PUT operations cannot exceed 5 GB in a single request; files between 5 GB and 5 TB require multipart upload.
- S3 bucket names cannot contain uppercase letters or underscores; they must strictly follow DNS subdomain conventions.

## Remember
- Amazon S3 stores flat objects within globally unique DNS-compliant buckets.
- A bucket holds unlimited objects, and individual objects can be up to 5 TB in size.
- S3 is an object store accessed via HTTP REST APIs, not a mounted local POSIX filesystem.
