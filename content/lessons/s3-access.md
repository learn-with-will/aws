---
slug: s3-access
title: "S3 access"
topic: storage
kind: task
summary: "Who may read the café's buckets: private-by-default settings, bucket policies vs. IAM policies, a presigned URL for one photo, and CORS for the order page."
goal: "Check a bucket's default protections, choose a bucket or IAM policy, require HTTPS, share one object with a presigned URL, and allow the order page with CORS."
requires: [versioning-and-object-lock, iam-policies, project-menu-page]
api: ["aws s3 presign", "aws s3api put-bucket-policy", "aws s3api put-bucket-cors"]
aliases: [s3-security-and-block-public-access, s3-bucket-policies-and-cors]
tags: [s3, security, bucket-policy, presigned-url, cors]
related: [iam-policies, roles-for-ec2, encryption-and-aws-kms, amazon-cloudfront]
---
## Why you need it

> **Key idea:** a bucket is **private** until someone opens it; most data leaks are a door left **open**.

The café's photo bucket now holds menu pictures, and the receipts bucket holds tax records. The
order page needs to show photos to customers. The accountant needs one receipt, once. Nobody else
should see the receipts at all. This lesson checks what protects a new bucket and opens exactly
the doors the café needs, one at a time.

## Private by default

> **Key idea:** a new bucket **blocks public access**, has **ACLs disabled** and **encrypts** every object.

Three settings protect every new bucket, without you doing anything:

- **Block Public Access.** Lesson 5.3 met its four settings: new buckets don't allow public access,
  and these settings override any policy that tries. Your account has the same four settings for
  all its buckets.
- **Object Ownership: Bucket owner enforced.** **ACLs** (access control lists), S3's older
  per-object permission system, are disabled. The bucket owner owns every object, and only policies
  decide access. AWS recommends keeping it that way.
- **Default encryption.** Since 5 January 2023, S3 encrypts every new object with **SSE-S3**, keys
  that S3 manages, at no extra cost. That's the `AES256` you saw in lesson 9.2. Lesson 21.2 adds
  your own keys with **SSE-KMS**.

> **You might think:** "My bucket is encrypted, so nobody can read the photos."
>
> **Actually:** encryption at rest protects the disks inside AWS. Anyone whose request S3 *allows*
> gets the data decrypted. What keeps strangers out is access control: Block Public Access and
> your policies.

## Bucket policies and IAM policies

> **Key idea:** **IAM policies** say what a principal may do; **bucket policies** say who may use a bucket.

Two kinds of policy (lesson 4.3) decide access to S3:

| | IAM policy (identity-based) | Bucket policy (resource-based) |
|---|---|---|
| Attached to | A user, group or role | The bucket |
| Names | Actions and resources | A `Principal` too |
| Good for | "The café API may read menu photos" | "Nobody may use this bucket without HTTPS"; other accounts |

Within one account, AWS's evaluation logic takes the union: an allow in **either** policy is
enough, and an explicit deny in either wins. Across accounts, both sides must allow. In practice:
grant your own people and roles access with IAM policies (lesson 12.2 does it for the café API),
and use bucket policies for rules that must hold for **everyone**, and for other accounts.

The rule every bucket should have comes from AWS's examples: deny any request not sent over HTTPS.
The `aws:SecureTransport` condition key is `false` for plain HTTP:

```json
// tls-only-policy.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "RestrictToTLSRequestsOnly",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": [
        "arn:aws:s3:::BUCKET_NAME",
        "arn:aws:s3:::BUCKET_NAME/*"
      ],
      "Condition": { "Bool": { "aws:SecureTransport": "false" } }
    }
  ]
}
```

It's a deny, so it can't make the bucket public; Block Public Access doesn't stop it.

## Presigned URLs

> **Key idea:** a **presigned URL** lends **your** permission for **one object**, for a **limited time**.

The accountant needs one receipt and has no AWS sign-in. A **presigned URL** is an ordinary HTTPS
address with a signature made from your credentials. Whoever has it can do that one action, such as
reading one object, until it expires. The bucket stays private.

The limits come from the S3 documentation:

- The CLI and SDKs accept up to 7 days (604,800 seconds); the CLI's default is one hour.
- A URL never outlives the credentials that signed it. If you signed in with `aws login` (lesson
  2.5) or use a role, your credentials are temporary, and the URL stops working when they expire,
  even if you asked for longer.
- Anyone who gets the URL can use it, so send it only to the person who needs it.

## CORS

> **Key idea:** **CORS** lets JavaScript on **another website** read from your bucket.

The order page at `https://order.cornercafe.example` uses JavaScript (`fetch`) to load photo
details from the bucket. Browsers block such cross-origin requests unless the server says the page's
**origin** is welcome. **CORS** (cross-origin resource sharing) is that answer. A bucket's CORS
configuration lists the origins and methods it accepts; S3 then adds the right headers to its
responses. Plain `<img>` tags don't need CORS; scripts reading the response do.

CORS isn't access control: it only tells browsers what to allow. A request still needs a policy or a
presigned URL to succeed.

## Try it

You need the two buckets from lessons 9.2 to 9.4 and the AWS CLI signed in as your administrative
user. Replace `7f3a` with your characters.

**Step 1. Check the defaults.**

```bash
export AWS_REGION=eu-west-1
BUCKET=cafe-photos-7f3a
aws s3api get-public-access-block --bucket "$BUCKET"
aws s3api get-bucket-ownership-controls --bucket "$BUCKET"
aws s3api get-bucket-encryption --bucket "$BUCKET" \
  --query 'ServerSideEncryptionConfiguration.Rules[0].ApplyServerSideEncryptionByDefault'
```

All four Block Public Access settings are `true`, ownership is `BucketOwnerEnforced`, and the
algorithm is `AES256`.

**Step 2. HTTPS only.** Save the policy above, then put your bucket's name in it:

```bash
sed "s/BUCKET_NAME/$BUCKET/" tls-only-policy.json > bucket-policy.json
aws s3api put-bucket-policy --bucket "$BUCKET" --policy file://bucket-policy.json
```

The CLI uses HTTPS by default, so your commands keep working.

**Step 3. A presigned URL.** Give the "accountant" five minutes to read the November receipts
from lesson 9.3:

```bash
RECEIPTS=cafe-receipts-7f3a
URL=$(aws s3 presign "s3://$RECEIPTS/receipts/2026-11.zip" --expires-in 300)
curl -s "$URL"
curl -s -o /dev/null -w '%{http_code}\n' "https://$RECEIPTS.s3.eu-west-1.amazonaws.com/receipts/2026-11.zip"
```

The first `curl` prints the file's content; the second, without a signature, prints `403`. After
five minutes, the first fails too.

**Step 4. CORS for the order page.**

```json
// photos-cors.json
{
  "CORSRules": [
    {
      "AllowedOrigins": ["https://order.cornercafe.example"],
      "AllowedMethods": ["GET", "HEAD"],
      "AllowedHeaders": ["*"],
      "MaxAgeSeconds": 3000
    }
  ]
}
```

```bash
aws s3api put-bucket-cors --bucket "$BUCKET" --cors-configuration file://photos-cors.json
URL=$(aws s3 presign "s3://$BUCKET/menu/latte.jpg" --expires-in 300)
curl -s -o /dev/null -D - -H "Origin: https://order.cornercafe.example" "$URL" | grep -i access-control
```

The response includes this header:

```text
Access-Control-Allow-Origin: https://order.cornercafe.example
```

Try another origin and the header is missing.

**Step 5. Clean up chapter 9.** Both buckets are versioned, so `aws s3 rm` would only add delete
markers. Wait until the one-day lock from lesson 9.4 has passed, then in the S3 console select each
bucket, choose **Empty**, which deletes every version and marker, and then **Delete**. Lesson 13.3
creates the photo bucket again.

## Common mistakes

- **Turning off Block Public Access to "make it work".** Use a presigned URL, a role, or CloudFront
  (lesson 20.2) instead.
- **Re-enabling ACLs.** Policies are clearer; AWS recommends keeping ACLs disabled.
- **Long-lived presigned URLs for private data.** Keep them short, and remember they can be
  forwarded.
- **`"AllowedOrigins": ["*"]`.** Name the sites that really need it.
- **Expecting CORS to protect data.** It only guides browsers.

## Recap

- New buckets block public access, disable ACLs and encrypt objects with SSE-S3.
- Within an account, an allow in an IAM policy or a bucket policy is enough; an explicit deny in
  either wins. Use bucket policies for rules for everyone, such as HTTPS only.
- Presigned URLs share one object for a limited time, never longer than the signing credentials.
- CORS lets scripts on named origins read from the bucket; it doesn't grant access.

**You now know how to keep the café's buckets private and still share what's needed.** Next,
chapter 10 stores the café's orders in a database, starting with lesson 10.1: databases on AWS.
