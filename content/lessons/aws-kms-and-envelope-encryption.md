---
slug: aws-kms-and-envelope-encryption
title: "AWS KMS and Envelope Encryption"
topic: production-architecture
kind: technique
summary: "Protect data keys using AWS Key Management Service (KMS) master keys and envelope encryption."
tags: ['kms', 'envelope-encryption', 'data-keys', 'cryptography']
related: ['defense-in-depth-on-aws', 'secrets-manager-vs-parameter-store', 's3-security-and-block-public-access']
---

> **In one line:** AWS KMS manages cryptographic keys, using envelope encryption to protect plaintext data keys securely.

## The idea
**AWS Key Management Service (AWS KMS)** makes it easy to create and manage cryptographic keys and control their use across a wide range of AWS services and in your applications.

Key Types in KMS:
- **AWS Owned Keys:** Created and managed entirely by AWS for internal service encryption. Free and invisible to customers.
- **AWS Managed Keys:** Automatically created by AWS services on your behalf (e.g. `aws/s3`, `aws/ebs`). Identified by an `aws/` prefix. You can view the key policy, but cannot modify or rotate it manually.
- **Customer Managed Keys (CMK):** Created, owned, and fully controlled by the customer. You define the key policy, IAM permissions, annual automatic rotation, and deletion schedule.

**Envelope Encryption:**
Encrypting large multi-gigabyte datasets directly inside KMS would overwhelm network connections and hit KMS API rate limits. Instead, KMS uses **Envelope Encryption**:
1. You call KMS to generate a unique **Data Key** protected by your KMS **KMS Key (Key Encryption Key)**.
2. KMS returns a plaintext data key AND an encrypted copy of that data key.
3. Your application encrypts data locally using the plaintext data key in memory, and then immediately zeroes out the plaintext key from memory.
4. The encrypted data is stored alongside the **encrypted data key**. To decrypt later, KMS decrypts only the small data key, which is then used locally to decrypt the payload.

## See it
```bash
# Create a Customer Managed Key (CMK) with automated annual rotation
aws kms create-key \
  --description "Production Customer Data Encryption Key" \
  --key-usage ENCRYPT_DECRYPT

aws kms enable-key-rotation --key-id 1234abcd-12ab-34cd-56ef-1234567890ab

# Request a Data Key for local envelope encryption
aws kms generate-data-key \
  --key-id 1234abcd-12ab-34cd-56ef-1234567890ab \
  --key-spec AES_256
```

> **Note:** KMS keys are Regional resources and never leave AWS Hardware Security Modules (HSMs) in plaintext.

## Go deeper
KMS keys are protected by both IAM policies and **KMS Key Policies**. Even an account administrator with full `AdministratorAccess` cannot manage or use a KMS key unless the key's resource policy explicitly grants access to the root account or that administrator.

Continuous architectural health is evaluated using the AWS Well-Architected Tool directly in the management console. Organizations perform periodic milestones reviews against official AWS lens standards (such as the Serverless Lens, SaaS Lens, or Financial Services Lens), surfacing high-risk issues and generating actionable remediation plans to align with cloud-native best practices.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Scheduling key deletion permanently deletes the cryptographic material after the waiting period (7 to 30 days); data encrypted with that key becomes permanently unrecoverable.
- High-frequency direct KMS calls can trigger API throttling; always use envelope encryption and S3 Bucket Keys.

## Remember
- AWS KMS provides centralized, hardware-backed cryptographic key management across AWS services.
- Envelope encryption encrypts plaintext data locally with a data key, protecting the data key with KMS.
- Customer Managed Keys allow custom key policies, IAM controls, and automatic annual rotation.
