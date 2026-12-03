---
slug: encryption-and-aws-kms
title: "Encryption and AWS KMS"
topic: security
kind: concept
summary: "Encryption in transit and at rest for the café, the three kinds of KMS keys, key policies, envelope encryption, rotation, and why deleting a key waits."
goal: "Tell encryption in transit from at rest, say what S3, EBS and RDS encrypt by default, choose a KMS key type, and explain envelope encryption and key policies."
requires: [defense-in-depth, s3-access, amazon-rds-for-postgresql]
api: ["aws kms create-key", "aws kms encrypt", "aws kms enable-key-rotation"]
aliases: [aws-kms-and-envelope-encryption]
tags: [security, encryption, kms, tls, s3]
related: [defense-in-depth, s3-access, secrets-manager-and-parameter-store, amazon-cloudfront]
---
## Why you need it

> **Key idea:** encryption protects data **on the way** (in transit) and **where it's kept** (at rest); **AWS KMS** holds the keys.

Lesson 21.1 ended at the innermost layer: the data. The café's orders, receipts and customer
e-mails travel across networks and sit on disks and in buckets. **Encryption** turns them into
unreadable bytes for anyone without the key, so a copied disk snapshot or an intercepted packet is
useless.

AWS encrypts much of this already. This lesson shows what's on by default, what you choose, and
where **AWS Key Management Service (AWS KMS)** fits.

## In transit

> **Key idea:** **TLS** protects data between two points; the café requires it at **every hop**.

**Encryption in transit** protects data while it moves. On the web that means **TLS**, the protocol
behind HTTPS. The café already uses it at each hop:

- **Customer to CloudFront**: the `redirect-to-https` viewer policy (lesson 20.2).
- **API to the database**: PostgreSQL connections with TLS, which RDS for PostgreSQL 15 and later
  requires by default (lesson 10.2).
- **Anyone to S3**: a bucket policy that denies requests without `aws:SecureTransport` (lesson 9.5).
- **Anything to AWS APIs**: the CLI and SDKs call AWS over HTTPS.

## At rest

> **Key idea:** **S3** encrypts every new object; **EBS** and **RDS** encrypt when you **ask**, and RDS only **at creation**.

**Encryption at rest** protects stored data. Each service has its own rules:

- **Amazon S3** encrypts every new object since 5 January 2023, at no extra cost, with **SSE-S3**
  (keys S3 manages). You can't turn that off. You can choose **SSE-KMS** instead, to use a KMS key
  you control.
- **Amazon EBS** encrypts a volume when you ask for it at creation, or always, once you turn on
  **encryption by default**: a setting per Region.
- **Amazon RDS** encrypts a DB instance only when you create it; the RDS docs say you can't encrypt
  it later, nor turn encryption off. To encrypt an existing one, you copy a snapshot with
  encryption and restore from the copy. Lesson 10.2 created `cafe-db` with `--storage-encrypted`
  for this reason.
- **AWS Secrets Manager** always encrypts secrets with a KMS key (lesson 13.1).

## AWS KMS and its keys

> **Key idea:** **customer managed** keys you control; **AWS managed** keys a service uses for you; **AWS owned** keys you never see.

AWS KMS creates and protects **KMS keys**. A key never leaves KMS unencrypted; you send data to KMS,
or ask it for keys derived from yours. There are three kinds:

| Kind | Who controls it | Cost |
|---|---|---|
| Customer managed | You: policy, rotation, deletion | Monthly fee, plus use |
| AWS managed | A service, in your account | Use only |
| AWS owned | A service, in its own account | None to you |

AWS managed keys have aliases such as `aws/ebs` and are now a legacy type: since 2021, new AWS services encrypt by default with AWS
owned keys instead. Choose a **customer managed key** when you need to decide who may use it, see
every use in CloudTrail, or share encrypted data with another account.

Every KMS key has a **key policy**: a resource-based policy on the key itself, which must allow
access before any IAM policy can. A key created with the CLI and no policy gets a default one that
lets the account's IAM policies grant access.

## Envelope encryption

> **Key idea:** KMS encrypts a small **data key**; the data key encrypts the **data**.

KMS's `Encrypt` call accepts at most 4,096 bytes with a symmetric key: enough for a password, not
for a receipt archive. Services use **envelope encryption** instead:

```sequence
@steps
actor s: S3 | storing a receipt @neutral
actor k: AWS KMS | alias/cafe @primary
actor d: Disk | encrypted object @green
s -> k: GenerateDataKey
k -> s: data key, plain and encrypted
note s: encrypts the receipt with the plain data key
s -> d: encrypted receipt + encrypted data key
note s: forgets the plain data key
```

To read the receipt, S3 sends the encrypted data key to KMS, which decrypts it only if the caller is
allowed to use the KMS key. The KMS key itself never leaves KMS, and access to it is checked on every
decryption. An **S3 Bucket Key** reuses a short-lived bucket-level key for many objects, which the
S3 docs say can cut KMS request costs by up to 99 %.

## The café's key

> **Key idea:** a customer managed key with an **alias**, yearly **rotation**, and a **waiting period** before deletion.

```bash
export AWS_REGION=eu-west-1
KEY=$(aws kms create-key --description "Corner Cafe data" \
  --tags TagKey=Project,TagValue=cafe --query KeyMetadata.KeyId --output text)
aws kms create-alias --alias-name alias/cafe --target-key-id "$KEY"
aws kms enable-key-rotation --key-id "$KEY" --rotation-period-in-days 365
```

An **alias** such as `alias/cafe` is a friendly name you can point at a new key later. **Automatic
key rotation** creates new key material every rotation period, 365 days by default and anywhere
from 90 to 2,560 days; old data stays readable because KMS keeps the older material. AWS managed
keys rotate every year by themselves.

A small secret can go straight through KMS:

```bash
printf 'Wi-Fi password: espresso42' > note.txt
aws kms encrypt --key-id alias/cafe --plaintext fileb://note.txt \
  --query CiphertextBlob --output text | base64 --decode > note.enc
aws kms decrypt --ciphertext-blob fileb://note.enc \
  --query Plaintext --output text | base64 --decode
```

`decrypt` needs no key ID: the ciphertext records which symmetric key encrypted it. To make the
receipts bucket use the key, with a Bucket Key, set its default encryption from a file
`receipts-encryption.json` that names the key's ARN:

```json
// receipts-encryption.json
{
  "Rules": [
    {
      "ApplyServerSideEncryptionByDefault": {
        "SSEAlgorithm": "aws:kms",
        "KMSMasterKeyID": "KEY_ARN"
      },
      "BucketKeyEnabled": true
    }
  ]
}
```

```bash
aws s3api put-bucket-encryption --bucket cafe-receipts-7f3a \
  --server-side-encryption-configuration file://receipts-encryption.json
```

Deleting a KMS key destroys every piece of data encrypted with it, so KMS makes you wait: a
waiting period of 7 to 30 days, 30 by default, during which you can cancel. Disabling a key first is
a safer test.

```bash
aws kms delete-alias --alias-name alias/cafe
aws kms schedule-key-deletion --key-id "$KEY" --pending-window-in-days 7
```

> **You might think:** "Encrypted data is safe, whoever can reach it."
>
> **Actually:** encryption at rest protects against stolen disks and copied snapshots. A caller
> allowed to use the key, like the API's role, reads the data in plain text. Access control and
> encryption work together.

## Common mistakes

- **Unencrypted RDS instances.** Encryption must be chosen at creation.
- **Deleting a key to "clean up".** Everything encrypted with it becomes unreadable; disable first.
- **Key policies nobody can use.** A policy without the account statement can lock you out.
- **SSE-KMS without a Bucket Key on busy buckets.** Every object request then calls KMS.

## Recap

- TLS protects data in transit at every hop; encryption at rest protects stored data.
- S3 encrypts every new object; EBS by request or default setting; RDS only at creation.
- KMS keys are customer managed, AWS managed or AWS owned; every key has a key policy.
- Envelope encryption: a data key encrypts the data, and KMS protects the data key.
- Rotation creates new key material; deletion waits 7 to 30 days.

**You now know where the café's data is encrypted and who holds the keys.** Next, lesson 21.3 meets
the services that watch for threats and block attacks.
