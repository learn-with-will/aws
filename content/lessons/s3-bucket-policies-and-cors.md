---
slug: s3-bucket-policies-and-cors
title: "S3 Bucket Policies and CORS"
topic: storage-s3
kind: technique
summary: "Control bucket access with resource-based JSON policies and allow web assets with CORS."
tags: ['bucket-policy', 'cors', 'json', 'permissions']
related: ['s3-security-and-block-public-access', 'iam-policies-and-json', 'cloudfront-cdn-and-caching']
---

> **In one line:** Bucket policies enforce resource-level access rules, while CORS allows client-side browser requests across domains.

## The idea
Managing security at scale requires granular resource controls:

- **S3 Bucket Policies:** Resource-based JSON policies attached directly to an S3 bucket. Unlike IAM policies (which attach to users or roles), bucket policies govern who can access the bucket from any account, anonymous web users, or VPC network endpoints.
  - Bucket policies always include a **`Principal`** element specifying the authorized identity (e.g. an IAM role ARN or another AWS account ID).
  - Common use cases include enforcing SSL/TLS in transit, granting cross-account access, restricting access to specific VPC endpoints, and granting read permissions to CloudFront.
- **Cross-Origin Resource Sharing (CORS):** A web browser security mechanism that restricts a web application loaded in one domain from interacting with resources hosted in another domain.
  - If your web app hosted at `https://www.example.com` uses JavaScript `fetch()` to load fonts, images, or JSON data stored in `s3://my-assets-bucket`, S3 will reject the request with a CORS error unless a CORS configuration is explicitly added to the bucket.

## See it
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowCloudFrontServicePrincipalReadOnly",
      "Effect": "Allow",
      "Principal": {
        "Service": "cloudfront.amazonaws.com"
      },
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::my-web-assets-2026/*",
      "Condition": {
        "StringEquals": {
          "AWS:SourceArn": "arn:aws:cloudfront::123456789012:distribution/EDFDVBD632BHDS5"
        }
      }
    }
  ]
}
```

```bash
# Configure CORS to allow frontend web applications to fetch assets
aws s3api put-bucket-cors \
  --bucket my-web-assets-2026 \
  --cors-configuration '{"CORSRules":[{"AllowedHeaders":["*"],"AllowedMethods":["GET","HEAD"],"AllowedOrigins":["https://www.example.com"],"MaxAgeSeconds":3000}]}'
```

> **Tip:** When serving assets across web domains, restrict the `AllowedOrigins` and `AllowedMethods` arrays in your CORS rule to specific trusted domains rather than "*".

## Go deeper
When evaluating permissions for an S3 request, AWS evaluates both the caller's IAM policy AND the S3 bucket policy. For same-account access, an Allow in either policy is sufficient (provided no explicit Deny exists). For cross-account access, BOTH the external account IAM policy and the bucket policy must contain explicit Allow statements.

## Watch out
- Omitting the trailing /* in the bucket policy Resource ARN (e.g. arn:aws:s3:::my-bucket instead of arn:aws:s3:::my-bucket/*) breaks object-level actions like s3:GetObject.
- Allowing wildcard origins ("AllowedOrigins": ["*"]) in CORS configurations for sensitive authenticated data risks cross-site data leakage.

## Remember
- Bucket policies are resource-based JSON documents attached directly to S3 buckets.
- Bucket policies require a Principal element defining the allowed or denied identities.
- CORS configurations must be explicitly added to S3 buckets serving assets to client-side browser JavaScript.
