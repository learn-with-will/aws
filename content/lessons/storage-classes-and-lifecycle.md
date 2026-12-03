---
slug: storage-classes-and-lifecycle
title: "Storage classes and lifecycle"
topic: storage
kind: task
summary: "Pay less for data you rarely open: S3's storage classes, their minimum durations and retrieval trade-offs, and a lifecycle rule that ages the café's receipts."
goal: "Compare S3 storage classes by access, retrieval and minimum duration, choose one per kind of data, and write a lifecycle rule that moves and expires objects."
requires: [s3-buckets-and-objects, aws-pricing]
api: ["aws s3 cp --storage-class", "put-bucket-lifecycle-configuration"]
aliases: [s3-storage-classes, s3-lifecycle-management]
tags: [s3, storage-classes, lifecycle, glacier, cost]
related: [s3-buckets-and-objects, versioning-and-object-lock, cost-optimization, backups-and-recovery-objectives]
---
## Why you need it

> **Key idea:** data that's **rarely read** can live in **cheaper** storage, if you accept slower or costlier reads.

The café uploads one archive of receipts per month: `receipts/2026-11.zip` and so on. For a month
or two, the accountant opens them now and then. After a year, nobody does, but the café keeps them
for seven years, in case of a tax inspection. Keeping all of that in the default storage class
means paying top price for data that sits untouched.

S3 has several **storage classes** with different prices for storing and for reading, and
**lifecycle rules** that move objects between them as they age.

## Storage classes

> **Key idea:** cheaper storage comes with **retrieval fees**, **minimum durations** or **slower** access.

Every object has a storage class, chosen when you upload it or changed later by a lifecycle rule.
The S3 documentation compares them like this (prices left out: they vary by Region and change):

| Class | Made for | Read in |
|---|---|---|
| S3 Standard | Frequent access | Milliseconds |
| S3 Intelligent-Tiering | Unknown or changing access | Milliseconds (optional archive tiers slower) |
| S3 Standard-IA | About once a month | Milliseconds |
| S3 One Zone-IA | Data you can recreate | Milliseconds |
| S3 Glacier Instant Retrieval | About once a quarter | Milliseconds |
| S3 Glacier Flexible Retrieval | About once a year | Minutes to hours, after a restore |
| S3 Glacier Deep Archive | Less than once a year | Hours, after a restore |
| S3 Express One Zone | Very fast access in one zone | Single-digit milliseconds |

**One Zone-IA** and **Express One Zone** keep data in a single Availability Zone; every other class
stores it across at least three. Five rules explain most surprises:

- **Minimum storage duration.** Delete, overwrite or move an object out of Standard-IA before 30
  days, and you still pay for 30. The same goes for 90 days in Glacier Instant and Flexible
  Retrieval, and 180 in Deep Archive.
- **Minimum billable size.** Standard-IA, One Zone-IA and Glacier Instant Retrieval charge every
  object as at least 128 KB.
- **Retrieval fees.** Standard-IA, One Zone-IA and Glacier Instant Retrieval charge per GB you read.
- **No minimum.** Standard, Intelligent-Tiering and Express One Zone have no minimum duration.
- **Restores.** Objects in Glacier Flexible Retrieval and Deep Archive can't be read directly; you
  first **restore** a temporary copy, which takes minutes to hours.

**Intelligent-Tiering** moves each object between access tiers by itself, based on how often it's
read, for a small monitoring fee per object and with no retrieval fees. It suits data whose use you
can't predict. **Express One Zone** is the opposite of an archive: it lives in special **directory
buckets** in one Availability Zone, for workloads such as analytics that need the lowest latency.
The café needs neither.

> **You might think:** "Glacier Deep Archive is the cheapest class, so I'll put everything there."
>
> **Actually:** it's the cheapest to *store*. Every read needs a restore that takes hours and has
> its own fee, and anything removed within 180 days is charged for 180. Menu photos read every
> minute belong in S3 Standard.

## Lifecycle rules

> **Key idea:** a **lifecycle rule** **transitions** objects to cheaper classes and **expires** them, by age and by prefix.

A bucket's **lifecycle configuration** holds rules. Each rule has a **filter** (such as a prefix),
a status and actions:

- **Transition** moves objects to another class a number of days after they were created.
- **Expiration** deletes them after a number of days.

Transitions go one way, downwards: Standard to Standard-IA to the Glacier classes, never back up.
AWS adds two practical rules. By default, objects smaller than 128 KB aren't transitioned at all,
because the transition request would cost more than it saves; that's why the café archives a whole
month of receipts in one file instead of keeping thousands of small ones. And you can't plan a
transition that cuts short a class's minimum duration: after 90 days in Glacier Flexible Retrieval,
for example, Deep Archive can follow at day 180 at the earliest.

The café's plan for receipts:

```flow
std: S3 Standard | first 30 days @primary
ia: Standard-IA | until day 90 @blue
gfr: Glacier Flexible | until day 365 @neutral
gda: Glacier Deep Archive | until year 7 @neutral
std -> ia: day 30
ia -> gfr: day 90
gfr -> gda: day 365
```

After 2,557 days (seven years), the rule deletes them.

## Try it

You need the AWS CLI signed in as your administrative user. Replace `7f3a` with your own characters
(lesson 9.2). A few small files cost next to nothing; Glacier minimums don't apply until a rule has
moved something there, which takes 90 days.

**Step 1. The receipts bucket.**

```bash
export AWS_REGION=eu-west-1
RECEIPTS=cafe-receipts-7f3a
aws s3 mb "s3://$RECEIPTS" --tags Project cafe
```

**Step 2. A month of receipts.** Any file will do as a stand-in for the monthly archive:

```bash
echo "Receipts for November" > 2026-11.zip
aws s3 cp 2026-11.zip "s3://$RECEIPTS/receipts/2026-11.zip"
aws s3api head-object --bucket "$RECEIPTS" --key receipts/2026-11.zip \
  --query StorageClass
```

The last command prints `null`: S3 leaves out the storage class for objects in S3 Standard.

**Step 3. The lifecycle rule.** Save it as a file:

```json
// receipts-lifecycle.json
{
  "Rules": [
    {
      "ID": "receipts-archive",
      "Filter": { "Prefix": "receipts/" },
      "Status": "Enabled",
      "Transitions": [
        { "Days": 30, "StorageClass": "STANDARD_IA" },
        { "Days": 90, "StorageClass": "GLACIER" },
        { "Days": 365, "StorageClass": "DEEP_ARCHIVE" }
      ],
      "Expiration": { "Days": 2557 }
    }
  ]
}
```

In the API, `GLACIER` is the name of S3 Glacier Flexible Retrieval.

```bash
aws s3api put-bucket-lifecycle-configuration \
  --bucket "$RECEIPTS" \
  --lifecycle-configuration file://receipts-lifecycle.json
aws s3api get-bucket-lifecycle-configuration --bucket "$RECEIPTS" \
  --query 'Rules[].[ID,Status]'
```

The second command shows `receipts-archive` and `Enabled`. Lifecycle actions run in the
background, so the first transition happens around 30 days after each upload, not to the minute.

**Step 4. A class at upload time.** A scan you know nobody will open soon can go straight to a
cheaper class:

```bash
aws s3 cp 2026-11.zip "s3://$RECEIPTS/scans/2026-11.zip" --storage-class STANDARD_IA
aws s3api head-object --bucket "$RECEIPTS" --key scans/2026-11.zip --query StorageClass
```

It prints `"STANDARD_IA"`. The rule doesn't touch it: its key doesn't start with `receipts/`.
Delete it again; it's charged for 30 days anyway:

```bash
aws s3 rm "s3://$RECEIPTS/scans/2026-11.zip"
```

Keep the receipts bucket for lesson 9.4.

## Common mistakes

- **Archiving small objects one by one.** Under 128 KB they don't transition by default; bundle them.
- **Forgetting minimum durations.** Moving data out early is charged as if it stayed.
- **Archiving data the app still reads.** Glacier Flexible Retrieval and Deep Archive need a
  restore first.
- **One Zone-IA for the only copy.** It doesn't survive the loss of its zone.
- **A rule without a filter.** It applies to the whole bucket, photos included.

## Recap

- Storage classes trade storage price against retrieval fees, minimum durations and access speed.
- Standard-IA and One Zone-IA have 30-day minimums; Glacier Instant and Flexible Retrieval 90;
  Deep Archive 180.
- Glacier Flexible Retrieval and Deep Archive need a restore before reading.
- Lifecycle rules transition objects downwards and expire them, by prefix and age; by default they
  skip objects under 128 KB.

**You now know how to keep data cheaply for as long as it's needed.** Next, lesson 9.4 protects
objects from being deleted or overwritten: versioning and Object Lock.
