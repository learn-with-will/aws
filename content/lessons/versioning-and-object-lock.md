---
slug: versioning-and-object-lock
title: "Versioning and Object Lock"
topic: storage
kind: task
summary: "Undo mistakes in S3: versions and delete markers bring back a deleted photo, Object Lock keeps receipts from being changed, and replication copies them away."
goal: "Turn on versioning, recover an overwritten or deleted object, explain delete markers, lock objects in governance or compliance mode, and describe replication."
requires: [s3-buckets-and-objects, storage-classes-and-lifecycle]
api: ["aws s3api put-bucket-versioning", "aws s3api list-object-versions", "aws s3api put-object-lock-configuration"]
aliases: [s3-versioning-and-object-lock]
tags: [s3, versioning, object-lock, delete-markers, replication]
related: [s3-buckets-and-objects, storage-classes-and-lifecycle, backups-and-recovery-objectives, disaster-recovery-strategies]
---
## Why you need it

> **Key idea:** S3 rarely **loses** data, but people **delete** and **overwrite** it; versioning lets you undo that.

Lesson 9.2 said S3 is designed for eleven nines of durability. That protects against failing
disks, not against a colleague who uploads the wrong `latte.jpg` over the right one, or a script
that deletes `menu/`. Without versioning, both are permanent.

The café has a second worry: receipts kept for tax purposes must not be changed or deleted, not
even by an administrator in a hurry. This lesson covers both: **versioning** to undo mistakes and
**Object Lock** to prevent them.

## Versions

> **Key idea:** with **versioning**, every upload adds a **new version**; older ones stay as **noncurrent** versions.

A bucket is in one of three versioning states: **unversioned** (the default), **enabled** or
**suspended**. Once enabled, a bucket can never return to unversioned; you can only suspend
versioning, which stops new versions without removing old ones.

With versioning enabled, every object version gets a **version ID**:

- **Uploading** to an existing key adds a new **current version**; the old one becomes
  **noncurrent** and stays.
- **Reading** without a version ID returns the current version. With `--version-id`, you get any
  version.
- **Deleting** without a version ID removes nothing. S3 adds a **delete marker**, which becomes the
  current version, so the object seems gone. Remove the marker and it's back.
- **Deleting a specific version ID** removes that version for good.

Every version is stored and billed. A lifecycle rule (lesson 9.3) can expire noncurrent versions
after some days, so the undo window doesn't grow forever. In a versioned bucket, a rule's
**Expiration** adds a delete marker; it's **NoncurrentVersionExpiration** that deletes old versions
for good.

## Object Lock

> **Key idea:** **Object Lock** stops a version from being overwritten or deleted until its **retain-until date**.

**S3 Object Lock** stores objects as **WORM**: write once, read many. It works only with versioning
enabled, and once a bucket has Object Lock, you can't turn it off or suspend versioning.

A lock protects one **object version**, in one of two ways:

- A **retention period** protects it until a **retain-until date**. You set it per object, or as a
  **default retention** on the bucket that applies to every new version.
- A **legal hold** protects it with no end date, until someone with permission removes it.

A retention period has one of two **modes**:

| | Governance mode | Compliance mode |
|---|---|---|
| Who can delete early | Users allowed to bypass it (below) | Nobody, not even the root user |
| Shorten or remove | Same users | Not possible |
| Use it for | Protection against mistakes; testing settings | Rules that say "must not be deleted" |

AWS's documentation is blunt about compliance mode: the only way to delete such an object before its
date is to close the AWS account. Try settings in governance mode first.

> **You might think:** "A locked object can't be deleted, so `aws s3 rm` on it fails."
>
> **Actually:** a delete without a version ID only adds a delete marker, and that's allowed. The
> locked version stays, safe and still billed, underneath. Object Lock blocks deleting or
> overwriting the *version*, not hiding it.

## Replication in brief

> **Key idea:** **replication** copies new objects to another bucket, in the same or another **Region**.

Versioning and locks don't help if the whole bucket, or its Region, is unavailable. **S3
Replication** copies new objects automatically to another bucket: **Cross-Region Replication** to
another Region, **Same-Region Replication** within one. Both buckets need versioning, and S3 uses an
IAM role you give it to copy. Objects that existed before you set it up need **Batch Replication**.
Chapter 23 uses replication in the café's disaster recovery plan.

## Try it

You need the photo bucket from lesson 9.2 and the receipts bucket from lesson 9.3, and the AWS CLI
signed in as your administrative user. Replace `7f3a` with your characters.

**Step 1. Versioning on the photo bucket.**

```bash
export AWS_REGION=eu-west-1
BUCKET=cafe-photos-7f3a
aws s3api put-bucket-versioning --bucket "$BUCKET" \
  --versioning-configuration Status=Enabled
```

**Step 2. An overwrite and a delete.** Upload the tea photo as `latte.jpg` by mistake, then delete
the object:

```bash
aws s3 cp photos/tea.jpg "s3://$BUCKET/menu/latte.jpg"
aws s3 rm "s3://$BUCKET/menu/latte.jpg"
aws s3 ls "s3://$BUCKET/menu/"
aws s3api list-object-versions --bucket "$BUCKET" --prefix menu/latte.jpg \
  --query '{versions: Versions[].[VersionId,IsLatest,Size], markers: DeleteMarkers[].[VersionId,IsLatest]}'
```

`ls` no longer lists `latte.jpg`. The versions list shows two versions (the original and the
mistaken upload) and one delete marker, which is the latest.

**Step 3. Undo the delete.** Delete the delete marker by its version ID:

```bash
MARKER=$(aws s3api list-object-versions --bucket "$BUCKET" --prefix menu/latte.jpg \
  --query 'DeleteMarkers[0].VersionId' --output text)
aws s3api delete-object --bucket "$BUCKET" --key menu/latte.jpg --version-id "$MARKER"
```

`latte.jpg` is back, but it's the tea photo. To restore the original, copy the oldest version over
the top; it becomes the newest. S3 lists versions newest first, so the oldest is the last one. The
original was uploaded before versioning was on, so its version ID is literally `null`:

```bash
OLD=$(aws s3api list-object-versions --bucket "$BUCKET" --prefix menu/latte.jpg \
  --query 'Versions[-1].VersionId' --output text)
aws s3api copy-object --bucket "$BUCKET" --key menu/latte.jpg \
  --copy-source "$BUCKET/menu/latte.jpg?versionId=$OLD"
```

**Step 4. Object Lock on the receipts bucket.** Enable versioning, then Object Lock with a default
retention. For this exercise, use governance mode and one day; the café's real setting would be
compliance mode and seven years:

```bash
RECEIPTS=cafe-receipts-7f3a
aws s3api put-bucket-versioning --bucket "$RECEIPTS" \
  --versioning-configuration Status=Enabled
aws s3api put-object-lock-configuration --bucket "$RECEIPTS" \
  --object-lock-configuration '{"ObjectLockEnabled": "Enabled", "Rule": {"DefaultRetention": {"Mode": "GOVERNANCE", "Days": 1}}}'
```

This can't be undone: the bucket keeps Object Lock and versioning for good.

**Step 5. Try to delete a locked version.**

```bash
aws s3 cp 2026-11.zip "s3://$RECEIPTS/receipts/2026-12.zip"
V=$(aws s3api head-object --bucket "$RECEIPTS" --key receipts/2026-12.zip \
  --query VersionId --output text)
aws s3api get-object-retention --bucket "$RECEIPTS" --key receipts/2026-12.zip
aws s3api delete-object --bucket "$RECEIPTS" --key receipts/2026-12.zip --version-id "$V"
```

The retention shows `GOVERNANCE` and a date one day ahead, and the delete fails with an access-denied
error. A user with the `s3:BypassGovernanceRetention` permission, such as your administrative user,
may bypass governance mode, but only by asking for it explicitly:

```bash
aws s3api delete-object --bucket "$RECEIPTS" --key receipts/2026-12.zip \
  --version-id "$V" --bypass-governance-retention
```

In compliance mode, that last command would fail too. Keep both buckets for lesson 9.5.

## Common mistakes

- **Versioning without a lifecycle rule for noncurrent versions.** Every old version is billed.
- **Trusting `aws s3 rm` to free space in a versioned bucket.** It only adds a delete marker.
- **Compliance mode as a first try.** Test in governance mode; compliance can't be shortened.
- **Thinking replication is a backup.** It copies a wrong upload as faithfully as a good one, and
  with delete marker replication turned on, deletes too; versions are what let you go back.

## Recap

- Versioning keeps every version; deletes without a version ID add a delete marker.
- Removing a delete marker brings an object back; copying an old version restores its content.
- Object Lock protects versions with retention periods or legal holds; governance mode can be
  bypassed with permission, compliance mode can't.
- Replication copies new objects to another bucket, in the same or another Region; both need
  versioning.

**You now know how to undo mistakes and lock records in S3.** Next, lesson 9.5 decides who may read
the café's buckets.
