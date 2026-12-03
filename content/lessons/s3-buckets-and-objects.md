---
slug: s3-buckets-and-objects
title: "S3 buckets and objects"
topic: storage
kind: task
summary: "The café's menu photos in S3: bucket names and Regions, keys that look like folders, durability and consistency, and the aws s3 and aws s3api commands."
goal: "Name and create a bucket in a Region, upload, list, download and sync objects under a prefix, explain durability and consistency, and choose s3 or s3api."
requires: [storage-on-aws, project-menu-page, aws-cli]
api: ["aws s3 cp", "aws s3 sync", "aws s3api list-objects-v2"]
aliases: [s3-durability-and-consistency, s3-basic-operations-cli]
tags: [s3, buckets, objects, prefixes, aws-cli]
related: [project-menu-page, storage-classes-and-lifecycle, s3-access, roles-for-ec2]
---
## Why you need it

> **Key idea:** files that more than one server needs belong in a **bucket**, not on a disk.

The café API shows a photo next to each menu item. If the photos live on an instance's disk, every
new instance needs its own copy, and the copies drift apart. In S3 there is one copy that every
instance, function and browser can reach. This lesson creates the café's photo bucket,
`cafe-photos-7f3a`, which lesson 4.3's policy already named, and works with its objects.

## Buckets

> **Key idea:** a bucket lives in **one Region**, and its **name** is unique across **every account** in the partition.

A **bucket** is created in one Region, and its objects stay there unless you copy them elsewhere.
Its name follows a few rules from the S3 documentation: 3 to 63 characters, lowercase letters,
numbers, hyphens and dots, starting and ending with a letter or number. You can't rename a bucket.

By default, bucket names share one **global namespace**: no two accounts in the same partition
(lesson 3.1) can have a bucket with the same name. That's why the course writes `cafe-photos-7f3a`:
the four characters at the end stand for your own. Pick four letters or digits now and use them
wherever the course writes `7f3a`.

AWS warns about a side effect: after you delete a bucket, its name can become free for anyone, who
then receives requests meant for you. AWS now recommends creating buckets in your **account
regional namespace**, where the name ends in your account ID, the Region and `-an`, such as
`cafe-photos-111122223333-eu-west-1-an`. Only your account can ever own such a name. The course
keeps the short names so that the commands stay readable, but for real projects it's the safer
choice.

## Objects and keys

> **Key idea:** an object's **key** is its full name; the slashes in it only **look** like folders.

An **object** is a file plus metadata, stored under a **key**: its name in the bucket, such as
`menu/latte.jpg`. S3 has no real folders. The console and the CLI show `menu/` as a folder because
the keys share the **prefix** `menu/` and use `/` as a **delimiter**. Listing with the prefix
`menu/` returns just the photos; a policy can allow just `menu/*` (lesson 4.3).

Each object has system metadata, such as its size, its **content type** (`image/jpeg`) and an
**ETag** that changes when the content changes. An object is written whole: to change one byte,
you upload the object again.

## Durability and consistency

> **Key idea:** S3 is designed for **eleven nines** of durability, and reads see **every completed write**.

The S3 documentation makes two promises that shape how you use it:

- **Durability.** S3 Standard is designed for 99.999999999 % durability of objects over a year,
  storing them on multiple devices across at least three Availability Zones. Losing an object to
  hardware failure is far less likely than deleting it by mistake, which lesson 9.4 guards against.
- **Strong read-after-write consistency.** Once an upload or delete succeeds, every following read
  and list sees it, in all Regions. Upload a photo and the API can serve it on the next request.

## Two sets of commands

> **Key idea:** `aws s3` works with **files and folders**; `aws s3api` maps **one to one** to the S3 API.

The CLI has two command sets for S3:

| | `aws s3` | `aws s3api` |
|---|---|---|
| Style | Like a file system: `cp`, `ls`, `mv`, `rm`, `sync` | One command per API operation |
| Several files | `--recursive` and `sync` | One object per call |
| Output | Plain text | JSON, filterable with `--query` |
| Use for | Moving files | Settings and exact details |

Lesson 5.3 used both: `s3api create-bucket` and `put-bucket-policy` for settings, `s3 cp` for the
pages. The rest of this chapter does the same.

## Try it

You need the AWS CLI signed in as your administrative user, and two or three JPEG images in a folder
`photos`, named `latte.jpg`, `tea.jpg` and so on; any pictures will do. Storing a few small files
costs very little.

**Step 1. The bucket.** `aws s3 mb` sets the Region's location constraint for you, and `--tags` adds
the tag (replace `7f3a` with your four characters):

```bash
export AWS_REGION=eu-west-1
BUCKET=cafe-photos-7f3a
aws s3 mb "s3://$BUCKET" --tags Project cafe
```

If it says `BucketAlreadyExists`, someone else has the name: choose other characters.

**Step 2. One upload.** `s3 cp` guesses the content type from the extension:

```bash
aws s3 cp photos/latte.jpg "s3://$BUCKET/menu/latte.jpg"
aws s3api head-object --bucket "$BUCKET" --key menu/latte.jpg \
  --query '[ContentType,ContentLength,ServerSideEncryption]'
```

The second command shows `image/jpeg`, the size in bytes and `AES256`: S3 encrypted the object
without being asked (lesson 9.5).

**Step 3. Sync the folder.** `sync` uploads only files that are new or changed:

```bash
aws s3 sync photos/ "s3://$BUCKET/menu/"
aws s3 sync photos/ "s3://$BUCKET/menu/"
```

The first run uploads the other photos and skips `latte.jpg`, which is already there; the second
uploads nothing. `sync` never deletes anything unless you add `--delete`.

**Step 4. List by prefix.** The text listing and the API listing show the same objects:

```bash
aws s3 ls "s3://$BUCKET/menu/"
aws s3api list-objects-v2 --bucket "$BUCKET" --prefix menu/ \
  --query 'Contents[].[Key,Size]' --output table
```

**Step 5. Download and compare.**

```bash
aws s3 cp "s3://$BUCKET/menu/latte.jpg" check.jpg
cmp photos/latte.jpg check.jpg && echo "same file"
```

`cmp` prints nothing and the line says `same file`.

Keep the bucket: lessons 9.4 and 9.5 use it, and 9.5 ends with deleting it.

> **You might think:** "I'll make a `menu` folder first, then put photos in it."
>
> **Actually:** there's nothing to create. Uploading `menu/latte.jpg` is enough; the "folder"
> appears because a key starts with `menu/`, and disappears when no key does. The console's
> **Create folder** button just stores an empty object whose key ends in `/`.

## Common mistakes

- **A bucket in the wrong Region.** It can't be moved; create a new one and copy the objects.
- **Capital letters or underscores in the name.** Bucket names allow neither.
- **Thinking a deleted name is yours to reuse.** Someone else may take it first.
- **`sync --delete` in the wrong direction.** It deletes from the *target* whatever the source
  lacks; check the order of the two arguments.
- **Editing an object in place.** Objects are replaced whole.

## Recap

- A bucket lives in one Region; its name is unique in the partition, unless you use your account
  regional namespace.
- Keys are full names; prefixes and the `/` delimiter make them look like folders.
- S3 is designed for eleven nines of durability and is strongly consistent for reads after writes.
- `aws s3` moves files (`cp`, `ls`, `sync`); `aws s3api` gives one command per API operation.

**You now know how to store and find objects in S3.** Next, lesson 9.3 makes old receipts cheaper to
keep with storage classes and lifecycle rules.
