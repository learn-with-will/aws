---
slug: s3-storage-classes
title: "S3 Storage Classes"
topic: storage-s3
kind: concept
summary: "Optimize storage costs across Standard, Intelligent-Tiering, Standard-IA, and Glacier archives."
tags: ['storage-classes', 'glacier', 'intelligent-tiering', 'cost']
related: ['s3-lifecycle-management', 's3-buckets-and-objects', 'cost-optimization-levers']
---

> **In one line:** S3 offers tiered storage classes optimizing cost based on access frequency, retrieval speed, and retention.

## The idea
Not all data requires immediate, high-performance availability at all times. Fresh application logs are accessed daily, but year-old compliance archives may never be opened. Amazon S3 provides tiered storage classes to minimize storage costs without sacrificing durability:

- **S3 Standard:** The default class for frequently accessed, active data. Delivers low latency and high throughput across ≥3 AZs.
- **S3 Intelligent-Tiering:** Automatically optimizes costs by monitoring access patterns and moving objects between access tiers (Frequent, Infrequent, Archive Instant, Archive) with **zero operational overhead and zero retrieval fees**. Ideal when access patterns are unpredictable or unknown.
- **S3 Standard-Infrequent Access (Standard-IA):** For data accessed less frequently but requiring immediate millisecond retrieval when requested (e.g. backups, disaster recovery files). Lower storage fee, but charges a per-GB retrieval fee.
- **S3 One Zone-Infrequent Access (One Zone-IA):** Stores data in a single AZ, reducing storage costs by 20% compared to Standard-IA. If that single AZ suffers physical destruction, data is lost.
- **S3 Glacier Flexible Retrieval:** Low-cost archive storage. Retrieval options range from Expedited (1–5 minutes) to Standard (3–5 hours) and Bulk (5–12 hours).
- **S3 Glacier Deep Archive:** The lowest-cost storage in the cloud (under $1 per TB per month). Designed for 7–10 year regulatory archives, with retrieval times of 9 to 12 hours.

## See it
| Storage Class | Availability | Retrieval Fee | Retrieval Latency | Minimum Duration |
|---|---|---|---|---|
| S3 Standard | 99.99% | None | Milliseconds | None |
| Intelligent-Tiering | 99.9% | None | Milliseconds (auto) | None (monitoring fee) |
| Standard-IA | 99.9% | Yes (per GB) | Milliseconds | 30 days |
| One Zone-IA | 99.5% (1 AZ) | Yes (per GB) | Milliseconds | 30 days |
| Glacier Flexible | 99.9% | Yes (per GB) | Minutes to hours | 90 days |
| Glacier Deep Archive | 99.9% | Yes (per GB) | 9–12 hours | 180 days |

```bash
# Change an existing object's storage class to Intelligent-Tiering
aws s3 cp s3://my-bucket/data.csv s3://my-bucket/data.csv \
  --storage-class INTELLIGENT_TIERING \
  --metadata-directive REPLACE
```

## Go deeper
S3 Intelligent-Tiering is the only cloud storage class that delivers automatic cost savings for data with unknown or changing access patterns without performance impact, retrieval fees, or lifecycle rule management. It charges a tiny monthly monitoring fee per 10,000 objects.

Modern cloud storage architectures implement S3 Replication Time Control (S3 RTC) to satisfy stringent data protection SLAs. RTC guarantees that 99.99% of new objects replicated across Regions or accounts complete replication within 15 minutes, supported by detailed CloudWatch metrics tracking replication latency, byte counts, and pending operations.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Transitioning files smaller than 128 KB to Infrequent Access or Glacier is billed as a full 128 KB object.
- Deleting objects from Glacier or Standard-IA before their minimum storage duration (30/90/180 days) incurs a pro-rated early deletion fee.

## Remember
- S3 Intelligent-Tiering automatically moves data between tiers with zero retrieval fees.
- Standard-IA and Glacier offer lower storage rates but charge fees when data is retrieved.
- Glacier Deep Archive provides the lowest storage cost in AWS for multi-year regulatory archives.
