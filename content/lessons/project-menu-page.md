---
slug: project-menu-page
title: "Project: the café's menu page on AWS"
topic: costs
kind: build
summary: "Track 1 in one project: a tagged S3 bucket, static website hosting, a bucket policy for public reads, the menu page online, its cost, and a clean delete."
goal: "Publish the café's menu page as an S3 static website with the AWS CLI, make only that bucket public, check the page and its cost, and delete the bucket."
requires: [budgets-and-billing-alerts, iam-policies, aws-cli]
aliases: []
tags: [project, s3, static-website, aws-cli, costs]
related: [iam-policies, budgets-and-billing-alerts, s3-buckets-and-objects, amazon-cloudfront]
---
## What you'll build

The café's menu page, live on the internet at an AWS address, using what Track 1 taught:

- An **S3 bucket** in the course Region (lesson 3.1), tagged `Project=cafe` so Cost Explorer can
  find it (lesson 5.2).
- **Static website hosting**, which serves the bucket's files as a website with no server to run.
- A **bucket policy** that lets anyone read the pages: a resource-based policy with a `Principal`
  (lesson 4.3).
- Two pages: the menu and a "not found" page.
- A look at the cost, then a command that deletes it all.

> **Amazon S3** (Simple Storage Service) stores files, called **objects**, in containers called
> **buckets**. Chapter 9 covers it in full. **Static website hosting** is a bucket setting that
> serves its objects as web pages: HTML, CSS, JavaScript and images, but no code that runs on a
> server.

```flow
browser: Visitor's browser | phone or laptop @neutral
web: Website endpoint | s3-website-eu-west-1 @primary
bucket: S3 bucket | cafe-menu-… @green
browser -> web: GET /
web -> bucket: reads index.html
```

**Cost:** you pay for the storage the files use, the requests for them and the data sent to
visitors; on the free plan, credits pay. For two small files that's very little, and the last
check deletes them.

## Steps

You need the AWS CLI signed in as your administrative user (lesson 2.5). The commands are for
Bash, in a folder `menu-page` with a subfolder `site`.

**Step 1. The two pages.** Create these files in `menu-page/site`:

```html
<!-- menu-page/site/index.html -->
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Corner Café – Menu</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 30rem; margin: 2rem auto; padding: 0 1rem; }
    li { display: flex; justify-content: space-between; padding: .4rem 0; }
  </style>
</head>
<body>
  <h1>Corner Café</h1>
  <p>Open every day, 8:00–18:00.</p>
  <ul>
    <li><span>Latte</span><span>3.50</span></li>
    <li><span>Tea</span><span>2.20</span></li>
    <li><span>Scone</span><span>2.80</span></li>
  </ul>
</body>
</html>
```

```html
<!-- menu-page/site/error.html -->
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Not found – Corner Café</title></head>
<body>
  <h1>Sorry, that page isn't on the menu.</h1>
  <p><a href="index.html">Back to the menu</a></p>
</body>
</html>
```

**Step 2. A name.** Bucket names are shared by all AWS accounts in the standard Regions, so
`cafe-menu` alone may well be taken. Names use lowercase letters, numbers, hyphens and periods.
`$RANDOM` adds a number:

```bash
export AWS_REGION=eu-west-1
BUCKET="cafe-menu-$RANDOM$RANDOM"
echo "$BUCKET"
```

**Step 3. The bucket, tagged.** Outside `us-east-1`, `create-bucket` needs the Region again as a
**location constraint**:

```bash
aws s3api create-bucket \
  --bucket "$BUCKET" \
  --create-bucket-configuration LocationConstraint="$AWS_REGION"
aws s3api put-bucket-tagging \
  --bucket "$BUCKET" \
  --tagging 'TagSet=[{Key=Project,Value=cafe}]'
```

A new bucket blocks all public access, has ACLs (an older per-object permission system) turned
off, and encrypts every object it stores.

**Step 4. Turn on static website hosting.**

```bash
aws s3 website "s3://$BUCKET/" \
  --index-document index.html \
  --error-document error.html
```

**Step 5. Allow a public policy on this bucket only.** **Block Public Access** has four settings.
Two of them are about bucket policies: `BlockPublicPolicy` rejects a policy that allows
public access, and `RestrictPublicBuckets` limits a public bucket to your own account. Turn those two off for this bucket and leave the two ACL
settings on:

```bash
aws s3api put-public-access-block \
  --bucket "$BUCKET" \
  --public-access-block-configuration \
  BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=false,RestrictPublicBuckets=false
```

Your account has the same four settings for all its buckets. If they're on there, step 6 fails;
the box at the end shows how to check.

**Step 6. The bucket policy.** This is AWS's example policy for a public website. `"Principal":
"*"` means everyone, and `s3:GetObject` only allows reading files, not listing or changing them:

```json
// menu-page/public-read-policy.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "PublicReadGetObject",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::BUCKET_NAME/*"
    }
  ]
}
```

`sed` puts your bucket name in place of `BUCKET_NAME`:

```bash
sed "s/BUCKET_NAME/$BUCKET/" public-read-policy.json > bucket-policy.json
aws s3api put-bucket-policy \
  --bucket "$BUCKET" \
  --policy file://bucket-policy.json
```

**Step 7. Upload the pages.** `aws s3 cp` guesses each file's content type from its extension,
so browsers show the pages instead of downloading them:

```bash
aws s3 cp site/ "s3://$BUCKET/" --recursive
```

**Step 8. Open the page.** In `eu-west-1`, the website address has this form (some Regions use a
dot instead of the dash before the Region):

```bash
echo "http://$BUCKET.s3-website-$AWS_REGION.amazonaws.com"
```

Open the address in a browser. It starts with `http://`: S3 website endpoints don't support
HTTPS. Chapter 20 puts CloudFront in front, with HTTPS, and makes the bucket private again.

## Check your work

**The menu shows.** The address from step 8 shows "Corner Café" and three items.

**The error page works.** Add `/no-such-page` to the address: you see "Sorry, that page isn't on
the menu."

**Both files are there, and only reading is public.**

```bash
aws s3 ls "s3://$BUCKET/"
```

It lists `error.html` and `index.html`. The public can read these two files by name, but the
policy doesn't let anyone list or change them.

**It's tagged.** `aws s3api get-bucket-tagging --bucket "$BUCKET"` shows `Project` = `cafe`.

**The cost is visible.** Leave the site up for a day, then open **Cost Explorer** (lesson 5.2),
group by **Service** and look for Amazon S3. Once the `Project` tag is active (step 4 of lesson
5.2; run it again now that a tagged bucket exists), you can also group by **Tag: Project**.

**It's gone when you're done.** `--force` deletes the objects first, then the bucket:

```bash
aws s3 rb "s3://$BUCKET" --force
```

Afterwards, the address from step 8 stops working.

**If something fails:**

- `BucketAlreadyExists` in step 3: someone else has the name. Go back to step 2.
- `AccessDenied` in step 6: Block Public Access is still on, for the bucket or for the account.
  AWS recommends keeping the account's settings on; if you turn them off for this project, turn
  them back on when you've deleted the bucket. This shows the account's settings:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
aws s3control get-public-access-block --account-id "$ACCOUNT"
```

- `403 Forbidden` on the page: the bucket policy is missing, or its bucket name doesn't match.

## Recap

- An S3 bucket in your Region, tagged at creation, holds the site's files; outside `us-east-1` it
  needs a location constraint.
- Static website hosting serves the bucket over HTTP with an index and an error document.
- Block Public Access is on by default; only the two policy settings were turned off, for one
  bucket.
- A bucket policy with `"Principal": "*"` and `s3:GetObject` makes the files readable, nothing
  more.
- Cost Explorer shows the cost by service, and by the `Project` tag once it's active;
  `aws s3 rb --force` removes everything.

**You've finished Track 1.** You know what the cloud is, how AWS is organized, where it runs, who
may do what, and what it costs. Track 2 builds the café's real app, starting with a server on
Amazon EC2.
