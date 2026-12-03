---
slug: storage-on-aws
title: "Storage on AWS"
topic: storage
kind: concept
summary: "Block, file and object storage: EBS, EFS, FSx and S3, the services that move data into AWS, and where each piece of the café's data belongs."
goal: "Tell block, file and object storage apart, match EBS, EFS, FSx and S3 to their uses, name the data transfer services, and place the café's data."
requires: [instance-types-and-ebs-volumes, availability-zones]
aliases: []
tags: [storage, ebs, efs, fsx, s3]
related: [instance-types-and-ebs-volumes, s3-buckets-and-objects, databases-on-aws, cloud-adoption-and-migration]
---
## Why you need it

> **Key idea:** different data needs **different storage**; the wrong choice costs money or loses data.

The café keeps more than one kind of data. Its API server needs a disk to boot from. Menu photos
are uploaded once and shown thousands of times. Receipts must be kept for years but are almost
never opened. Orders change every minute. If you put all of them on the API server's disk, the
first replaced instance (lesson 7.3) takes them with it.

AWS offers storage in three basic shapes, each with its own services. This lesson sorts them out
before the rest of the chapter goes deep into Amazon S3.

## Block, file and object

> **Key idea:** **block** storage is a disk for one server, **file** storage a shared folder, **object** storage a store of whole files reached over HTTP.

| Shape | Used by | Services |
|---|---|---|
| Block (a disk) | One server, as a drive | EBS, instance store |
| File (a shared folder) | Many servers, over the network | EFS, FSx |
| Object (named files with metadata) | Any program, over HTTPS | S3 |

- **Block storage** splits data into blocks that the operating system manages as a file system. It's
  fast and behaves like a local disk, but one volume normally belongs to one instance.
- **File storage** gives you folders and files that several servers can open at the same time, with
  the usual file permissions and locks.
- **Object storage** keeps each file as a whole **object** with a key (its name) and metadata. You
  don't edit part of an object; you upload a new version of all of it. In return it scales without
  limits you'd notice and can be reached from anywhere.

## Block storage: EBS

> **Key idea:** an **EBS volume** is a network disk in **one Availability Zone**, attached to an instance.

Lesson 6.3 covered **Amazon EBS** (Elastic Block Store) in detail. The points that matter here:

- An EBS volume lives in **one Availability Zone** and attaches to an instance in that zone.
- It keeps its data when the instance stops; **snapshots** copy it for backups and new volumes.
- The **instance store** on some instance types is faster but loses its data when the instance stops
  or is terminated.

The café uses EBS for what it's good at: the root volume each API instance boots from. Nothing on it
needs to survive the instance.

## File storage: EFS and FSx

> **Key idea:** **EFS** is a shared Linux file system that grows by itself; **FSx** offers specific file systems such as Windows.

**Amazon EFS** (Elastic File System) is a shared file system for Linux, reached with the NFS
protocol. AWS describes it as serverless and fully elastic: it grows and shrinks as you add and
remove files, with no size to choose. EC2 instances, containers (ECS, EKS, Fargate) and Lambda
functions can mount it. A **Regional** file system stores data across several Availability Zones;
a cheaper **One Zone** file system keeps it in one.

**Amazon FSx** runs well-known file systems for you, for workloads that need exactly that system:

- **FSx for Windows File Server**: Windows file shares (SMB) with Active Directory.
- **FSx for NetApp ONTAP** and **FSx for OpenZFS**: for teams moving storage they already run.
- **FSx for Lustre**: very fast storage for high-performance computing and machine learning.

The café doesn't need a shared file system. If its API instances had to share uploaded files, S3
would be the better choice, because any program can reach it and no server has to mount anything.

## Object storage: S3

> **Key idea:** **S3** stores any number of objects, up to **50 TB** each, across **at least three** Availability Zones.

You met **Amazon S3** in lesson 5.3, where a bucket served the menu page. The documentation gives
its basic numbers: objects of any size from zero up to 50 TB, and storage classes that keep data on
multiple devices across at least three Availability Zones in a Region (the exceptions, which use
one zone, come in lesson 9.3). It's designed for 99.999999999 % durability: "eleven nines".

S3 is where most applications keep files: images, documents, backups, logs, exports. Programs reach
it through the S3 API with the SDK or CLI, which is why the café's photos and receipts go there.
For applications that insist on files and folders, **S3 Files** presents a bucket as a shared file
system that servers and functions can mount; the café doesn't need it.

## Moving data in

> **Key idea:** **DataSync** copies data over the network; **Transfer Family** accepts SFTP; **Storage Gateway** connects on-site servers.

Sooner or later, data has to come from somewhere else. AWS has a service for each situation:

- **AWS DataSync** copies large amounts of data over the network, from file shares, other clouds or
  storage systems, into S3, EFS or FSx, with encryption and checks that the data arrived intact.
- **AWS Transfer Family** runs managed SFTP, FTPS, FTP and AS2 servers that store files directly in
  S3 or EFS. A supplier who sends its invoices by SFTP can keep doing so.
- **AWS Storage Gateway** connects servers in your own building to cloud storage. With **S3 File
  Gateway**, for example, an office server sees a file share whose files end up in S3.

For data too large for the network, AWS used to ship **Snow** devices. Since November 2025 they're
no longer available to new customers; AWS points them to DataSync, or to **AWS Data Transfer
Terminal**, a site where you bring your own storage devices to upload.

## The café's data

> **Key idea:** **disks** for servers, **S3** for files, a **database** for records.

```flow
api: API instances | EC2 @primary
ebs: EBS root volumes | boot disks @neutral
s3: Amazon S3 | photos, receipts @green
db: Database | orders, chapter 10 @blue
api -> ebs: boots from
api -> s3: reads photos
api -> db: reads and writes orders
```

| Data | Where | Lesson |
|---|---|---|
| Instance root volumes | EBS | 6.3 |
| Menu photos | S3, the photos bucket | 9.2 |
| Receipts kept for years | S3, the receipts bucket, cheaper classes over time | 9.3, 9.4 |
| Orders and customers | A managed database | Chapter 10 |

> **You might think:** "S3 is just a big disk; I could run the database on it."
>
> **Actually:** S3 stores whole objects and replaces them whole. A database changes small pieces of
> data many times a second and needs storage built for that. Chapter 10 uses a managed database,
> which comes with its own storage, and keeps S3 for files and backups.

## Common mistakes

- **Keeping uploads on an instance's disk.** They're lost when the instance is replaced.
- **Treating EBS as shared storage.** A volume serves one instance in one zone.
- **Using instance store for data you need.** It's gone after a stop.
- **Building an SFTP server on EC2.** Transfer Family runs one for you.

## Recap

- Block storage (EBS, instance store) is a disk for one instance; file storage (EFS, FSx) is
  shared over a network; object storage (S3) stores whole objects over HTTPS.
- EFS grows by itself and suits shared Linux files; FSx runs Windows, NetApp ONTAP, OpenZFS and
  Lustre file systems.
- S3 stores objects up to 50 TB, across at least three zones for most classes.
- DataSync, Transfer Family and Storage Gateway move data in; Snow devices are closed to new
  customers.

**You now know which storage fits which data.** Next, lesson 9.2 creates the café's photo bucket and
works with its objects.
