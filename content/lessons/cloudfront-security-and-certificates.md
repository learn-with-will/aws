---
slug: cloudfront-security-and-certificates
title: "CloudFront Security and Origin Access Control"
topic: integration-and-edge
kind: technique
summary: "Secure distributions with SSL/TLS via ACM, restrict S3 origins with OAC, and protect URLs with signed tokens."
tags: ['oac', 'acm', 'ssl', 'cloudfront-security']
related: ['cloudfront-cdn-and-caching', 's3-bucket-policies-and-cors', 'security-services-guardduty-waf-shield']
---

> **In one line:** Secure CloudFront using free SSL certificates from ACM and restrict S3 access using Origin Access Control.

## The idea
Exposing content through CloudFront provides significant security advantages when configured properly:

- **HTTPS at the Edge with AWS Certificate Manager (ACM):** You can bind custom SSL/TLS certificates (e.g. `www.example.com`) to your CloudFront distribution for free using ACM.
  - **Important Constraint:** Certificates used with CloudFront **must be provisioned in the `us-east-1` (N. Virginia) Region** because CloudFront operates as a global service.
- **Origin Access Control (OAC):** Secures Amazon S3 bucket origins.
  - Ensures that users **cannot bypass CloudFront** by navigating directly to the underlying S3 bucket URL.
  - The S3 bucket remains 100% private. An S3 bucket policy grants read access strictly to the CloudFront distribution's service principal (`cloudfront.amazonaws.com`) matching your distribution ARN.
  - OAC is the modern replacement for legacy Origin Access Identity (OAI), adding support for SSE-KMS encryption and dynamic PUT/POST requests.
- **Signed URLs and Signed Cookies:** Restricts access to premium, private, or subscription content (e.g. paid video streaming) by generating cryptographically signed, time-limited URLs.

## See it
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowCloudFrontOACReadOnly",
      "Effect": "Allow",
      "Principal": {
        "Service": "cloudfront.amazonaws.com"
      },
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::my-secure-bucket-2026/*",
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
# Associate AWS WAF web access control list with your CloudFront distribution
aws wafv2 associate-web-acl \
  --web-acl-arn arn:aws:wafv2:us-east-1:123456789012:global/webacl/EdgeSecurityWAF/123 \
  --resource-arn arn:aws:cloudfront::123456789012:distribution/EDFDVBD632BHDS5
```

> **Tip:** SSL/TLS certificates for CloudFront distributions managed via AWS Certificate Manager (ACM) must always be requested in the us-east-1 (N. Virginia) Region.

## Go deeper
CloudFront natively mitigates Distributed Denial of Service (DDoS) attacks through automatic integration with **AWS Shield Standard**. Malicious SYN floods and UDP reflection attacks are filtered and absorbed automatically at edge locations before reaching your origin.

Event-driven architectures utilize dead-letter queues (DLQs) and automated replay capabilities to guarantee message processing reliability. When consumer microservices fail to process messages after maximum retry thresholds, messages route safely to a DLQ for inspection, preventing poison-pill messages from blocking processing pipelines while preserving operational telemetry.

## Watch out
- Requesting an ACM certificate in us-west-2 for CloudFront; CloudFront distributions only accept certificates provisioned in us-east-1.
- Leaving S3 bucket permissions public when using CloudFront; always enforce Origin Access Control and block direct S3 public access.

## Remember
- Custom domain SSL/TLS certificates for CloudFront must be requested in the us-east-1 Region.
- Origin Access Control (OAC) ensures users cannot bypass CloudFront to reach S3 buckets directly.
- Signed URLs and signed cookies protect paid and private media assets with time-limited cryptographic tokens.
