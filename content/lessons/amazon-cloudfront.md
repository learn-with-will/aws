---
slug: amazon-cloudfront
title: "Amazon CloudFront"
topic: dns-and-content-delivery
kind: task
summary: "A CloudFront distribution in front of the café: a private photos bucket behind origin access control, the ALB for the API, caching, invalidations and HTTPS."
goal: "Put a distribution in front of a private S3 bucket with origin access control, choose cache behaviors, invalidate a file, and add a domain with ACM."
requires: [amazon-route-53, s3-access, edge-locations]
api: ["aws cloudfront create-distribution", "aws cloudfront create-invalidation", "aws acm request-certificate"]
aliases: [cloudfront-cdn-and-caching, cloudfront-security-and-certificates]
tags: [cloudfront, cdn, caching, origin-access-control, acm]
related: [edge-locations, amazon-route-53, s3-access, threat-detection-and-protection]
---
## Why you need it

> **Key idea:** a **distribution** serves the café from **edge locations** near each customer, over **HTTPS**, while the bucket stays **private**.

Lesson 3.3 introduced CloudFront: AWS's content delivery network, with points of presence around
the world. The café now has two reasons to use it. Menu photos load slowly for customers far from
Ireland, because every request travels to `eu-west-1`. And lesson 9.5 kept the photos bucket
private, which is right, but customers still need to see the photos.

CloudFront solves both: it caches the photos near customers, reads them from the private bucket
with its own permission, and answers over HTTPS.

## Distributions, origins and behaviors

> **Key idea:** a **distribution** has **origins** (where content comes from) and **cache behaviors** (which paths go where, and how they're cached).

A **distribution** is one CloudFront configuration with its own domain name, such as
`d111111abcdef8.cloudfront.net`. Inside it:

- **Origins** are where CloudFront fetches what it doesn't have: an S3 bucket, a load balancer or
  any web server.
- **Cache behaviors** match request **path patterns** to an origin and to settings. Patterns are
  checked in order and the first match wins; the **default behavior** (`*`) takes everything else.

The café's distribution has two origins:

| Path pattern | Origin | Cache policy |
|---|---|---|
| `/menu/*` | Photos bucket | CachingOptimized |
| Default (`*`) | `cafe-alb` | CachingDisabled |

A photo such as `/menu/latte.jpg` comes from the bucket and is cached. Everything else, including
the API's `/menu` route, goes to the load balancer uncached, because orders and prices must always
be fresh. For the API behavior, the **origin request policy** `AllViewer` passes every header,
cookie and query string on to the load balancer.

## Caching and TTLs

> **Key idea:** a **cache policy** sets how long objects stay at the edge (**TTL**) and what makes two requests "the same".

A **cache policy** decides the **TTL** (how long CloudFront keeps a copy) and the **cache key** (which
parts of a request make it a different object). The managed **CachingOptimized** policy keeps
objects for 24 hours by default, honors the origin's `Cache-Control` header between 1 second and
365 days, and leaves query strings and cookies out of the cache key. **CachingDisabled** caches
nothing.

The first request for a photo at an edge location is a **miss**: CloudFront fetches it from the
origin and answers with the header `X-Cache: Miss from cloudfront`. Later requests there are
**hits**, served from the cache: `Hit from cloudfront`.

When a photo changes before its TTL ends, you can **invalidate** it, so the next request fetches it
again. A monthly allowance of invalidation paths is free, and then each path is charged. For files
that change often, a new file name (`latte-v2.jpg`) is the better habit: nothing needs clearing.

## Origin access control

> **Key idea:** with **origin access control**, CloudFront **signs** its requests to S3, and the bucket policy allows **only that distribution**.

An **origin access control (OAC)** makes CloudFront sign every request to the bucket. The bucket
stays private, Block Public Access stays on, and the bucket policy allows the CloudFront service
principal, but only on behalf of one distribution:

```json
// photos-oac-policy.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowCloudFrontReadOnly",
      "Effect": "Allow",
      "Principal": { "Service": "cloudfront.amazonaws.com" },
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::BUCKET/*",
      "Condition": {
        "StringEquals": {
          "AWS:SourceArn": "arn:aws:cloudfront::ACCOUNT:distribution/DIST_ID"
        }
      }
    }
  ]
}
```

The older **origin access identity (OAI)** did a similar job. AWS recommends OAC instead: it works
with buckets encrypted with AWS KMS keys (lesson 21.2) and in all Regions. OAC needs the bucket's
REST endpoint as the origin, not an S3 **website** endpoint like lesson 5.3's.

> **You might think:** "CloudFront in front means the bucket can be public; it's cached anyway."
>
> **Actually:** a public bucket can be read directly, bypassing CloudFront's HTTPS, logging and
> protections. With OAC, the bucket answers only CloudFront, and only this distribution.

## HTTPS and your own domain

> **Key idea:** a custom domain needs an **ACM certificate** requested in **`us-east-1`**, whatever Region the café runs in.

Every distribution answers HTTPS on its `cloudfront.net` name. The **viewer protocol policy**
`redirect-to-https` sends any plain-HTTP request to HTTPS. For `www.cornercafe.example`:

1. Request a public certificate from **AWS Certificate Manager (ACM)** in **US East (N. Virginia)**:
   CloudFront only uses ACM certificates from `us-east-1`.
2. Prove you control the domain: ACM gives a `CNAME` record to add to the hosted zone (lesson 20.1).
   While the record stays, ACM renews the certificate by itself.
3. Add `www.cornercafe.example` to the distribution as an **alternate domain name**, with the
   certificate and the `sni-only` SSL support method.
4. In Route 53, create an alias `A` record for `www` pointing at the distribution.

```bash
CERT=$(aws acm request-certificate --region us-east-1 \
  --domain-name www.cornercafe.example --validation-method DNS \
  --query CertificateArn --output text)
aws acm describe-certificate --region us-east-1 --certificate-arn "$CERT" \
  --query 'Certificate.DomainValidationOptions[0].ResourceRecord'
```

CloudFront also offers **flat-rate pricing plans** (Free, Pro, Business and Premium) that bundle the
CDN with AWS WAF, DDoS protection, Route 53 DNS and more for a monthly price with no overage
charges, as an alternative to paying per request and per GB.

## Try it

You need the AWS CLI signed in as your administrative user, Node.js, a small `latte.jpg`, and the
two JSON files from this lesson in your folder (`photos-dist.json` is in step 2). **Cost:**
CloudFront requests and data transfer for a few tests cost almost nothing; the last step deletes
everything.

**Step 1. A private bucket with one photo, and an OAC.**

```bash
export AWS_REGION=eu-west-1
PHOTOS="cafe-photos-$RANDOM$RANDOM"
aws s3 mb "s3://$PHOTOS"
aws s3 cp latte.jpg "s3://$PHOTOS/menu/latte.jpg"
OAC=$(aws cloudfront create-origin-access-control \
  --origin-access-control-config Name="$PHOTOS",SigningProtocol=sigv4,SigningBehavior=always,OriginAccessControlOriginType=s3 \
  --query OriginAccessControl.Id --output text)
```

**Step 2. The distribution.** This configuration has one origin and the default behavior; the
café's second origin and behavior follow the same pattern:

```json
// photos-dist.json
{
  "CallerReference": "cafe-photos-REF",
  "Comment": "Corner Cafe menu photos",
  "Enabled": true,
  "Origins": { "Quantity": 1, "Items": [
    { "Id": "photos",
      "DomainName": "BUCKET.s3.eu-west-1.amazonaws.com",
      "OriginAccessControlId": "OAC_ID",
      "S3OriginConfig": { "OriginAccessIdentity": "" } } ] },
  "DefaultCacheBehavior": {
    "TargetOriginId": "photos",
    "ViewerProtocolPolicy": "redirect-to-https",
    "CachePolicyId": "658327ea-f89d-4fab-a63d-7e88639e58f6" }
}
```

The `CachePolicyId` is CachingOptimized's ID. Fill in the placeholders and create it:

```bash
sed -e "s/BUCKET/$PHOTOS/" -e "s/OAC_ID/$OAC/" -e "s/REF/$(date +%s)/" \
  photos-dist.json > dist.json
DIST=$(aws cloudfront create-distribution --distribution-config file://dist.json \
  --query Distribution.Id --output text)
CF=$(aws cloudfront get-distribution --id "$DIST" \
  --query Distribution.DomainName --output text)
```

**Step 3. The bucket policy for this distribution.**

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
sed -e "s/BUCKET/$PHOTOS/" -e "s/ACCOUNT/$ACCOUNT/" -e "s/DIST_ID/$DIST/" \
  photos-oac-policy.json > policy.json
aws s3api put-bucket-policy --bucket "$PHOTOS" --policy file://policy.json
aws cloudfront wait distribution-deployed --id "$DIST"
```

The waiter returns once the distribution is deployed to the edge, usually after several minutes.

**Step 4. Check.**

```bash
curl -sI "https://$CF/menu/latte.jpg" | grep -i -E '^HTTP|x-cache'
curl -sI "https://$CF/menu/latte.jpg" | grep -i -E '^HTTP|x-cache'
curl -sI "https://$PHOTOS.s3.eu-west-1.amazonaws.com/menu/latte.jpg" | head -n 1
```

The first request shows `200` and `Miss from cloudfront`, the second `Hit from cloudfront`. The
direct request to S3 gets `403`: the bucket answers only CloudFront.

**Step 5. Invalidate.** Upload a changed photo under the same name, then clear it from the edge:

```bash
aws s3 cp latte.jpg "s3://$PHOTOS/menu/latte.jpg"
aws cloudfront create-invalidation --distribution-id "$DIST" \
  --paths "/menu/latte.jpg"
```

**Step 6. Clean up.** A distribution must be disabled before it can be deleted, and each change
needs the latest `ETag`:

```bash
aws cloudfront get-distribution-config --id "$DIST" \
  --query DistributionConfig > cfg.json
ETAG=$(aws cloudfront get-distribution-config --id "$DIST" --query ETag --output text)
node -e 'const f="cfg.json",fs=require("fs"),c=JSON.parse(fs.readFileSync(f));c.Enabled=false;fs.writeFileSync(f,JSON.stringify(c))'
aws cloudfront update-distribution --id "$DIST" \
  --distribution-config file://cfg.json --if-match "$ETAG"
aws cloudfront wait distribution-deployed --id "$DIST"
ETAG=$(aws cloudfront get-distribution --id "$DIST" --query ETag --output text)
aws cloudfront delete-distribution --id "$DIST" --if-match "$ETAG"
ETAG=$(aws cloudfront get-origin-access-control --id "$OAC" --query ETag --output text)
aws cloudfront delete-origin-access-control --id "$OAC" --if-match "$ETAG"
aws s3 rb "s3://$PHOTOS" --force
```

## Common mistakes

- **A public bucket behind CloudFront.** Keep it private and use OAC.
- **The certificate in the café's Region.** CloudFront needs it in `us-east-1`.
- **Caching the API.** Prices and orders must use CachingDisabled, or customers see stale data.
- **Invalidating everything after every change.** Use new file names for files that change.
- **Deleting a distribution without disabling it.** CloudFront refuses; disable, wait, then delete.

## Recap

- A distribution has origins and cache behaviors; the first matching path pattern wins.
- Cache policies set TTLs and the cache key; `X-Cache` shows a miss or a hit.
- Invalidations clear objects early; versioned file names avoid them.
- Origin access control lets a private bucket answer only one distribution.
- A custom domain needs an ACM certificate from `us-east-1` and an alias record in Route 53.

**You now know how to serve the café through CloudFront, fast and over HTTPS.** Next, chapter 21
looks at security as a whole, starting with lesson 21.1: defense in depth.
