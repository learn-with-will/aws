---
slug: comparing-iac-tools
title: "Comparing CloudFormation, CDK, and Terraform"
topic: observability-and-iac
kind: concept
summary: "Evaluate native CloudFormation YAML, programmatic AWS CDK TypeScript/Python, and multi-cloud Terraform."
tags: ['cdk', 'terraform', 'cloudformation', 'tool-comparison']
related: ['cloudformation-templates', 'iac-principles-and-benefits', 'cloudformation-stacks-and-changesets']
---

> **In one line:** Choose CloudFormation for native YAML, AWS CDK for programming languages, and Terraform for multi-cloud parity.

## The idea
While AWS CloudFormation provides native Infrastructure as Code, modern DevOps teams evaluate three primary tools:

- **AWS CloudFormation (YAML/JSON):**
  - Native, managed AWS service requiring zero client-side state file management.
  - Highly reliable, supported by AWS Support, and free (you pay only for provisioned resources).
  - Can feel verbose and repetitive for complex enterprise architectures.
- **AWS Cloud Development Kit (AWS CDK):**
  - An open-source software development framework allowing you to define cloud resources using modern programming languages (**TypeScript, Python, Java, Go, C#**).
  - Uses object-oriented constructs with sensible security defaults (e.g. `bucket.grantRead(lambdaFunction)` automatically writes the least-privilege IAM policy).
  - **Synthesizes into standard CloudFormation templates** under the hood, retaining all CloudFormation deployment and rollback guarantees.
- **HashiCorp Terraform:**
  - Industry-standard open-source tool using HashiCorp Configuration Language (HCL).
  - Multi-cloud provider model (manages AWS, Azure, Google Cloud, GitHub, Datadog in a single workflow).
  - Requires managing and securing a remote **State File** (e.g. in S3 with DynamoDB locking).

## See it
| Feature | AWS CloudFormation | AWS CDK | HashiCorp Terraform |
|---|---|---|---|
| Language | YAML / JSON | TypeScript, Python, Go, Java | HCL (HashiCorp Config Lang) |
| State Management | Fully managed by AWS control plane | Managed via CloudFormation | Customer-managed State File |
| Scope | AWS Only | AWS Only (via CloudFormation) | Multi-cloud (AWS, GCP, Azure, etc.) |
| Abstraction Level | Low (declarative raw resources) | High (L2/L3 reusable constructs) | Medium (declarative modules) |
| Best For | Native AWS shops, strict governance | Modern developers wanting code | Multi-cloud enterprise operations |

```python
# AWS CDK example (Python) synthesizing an encrypted, versioned S3 bucket
import aws_cdk as cdk
from aws_cdk import aws_s3 as s3

class StorageStack(cdk.Stack):
    def __init__(self, scope: cdk.App, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)
        s3.Bucket(
            self, "MySecureBucket",
            encryption=s3.BucketEncryption.S3_MANAGED,
            versioned=True,
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
        )
```

## Go deeper
AWS CDK "Constructs" represent reusable cloud components. Level 1 (L1) constructs are direct 1:1 mappings to raw CloudFormation resources. Level 2 (L2) constructs wrap resources with sensible AWS best practices and boilerplate helpers. Level 3 (L3) constructs provide entire multi-tier architectures in a single line (e.g. `ApplicationLoadBalancedFargateService`).

Modern Infrastructure as Code pipelines enforce Automated Policy as Code using tools like AWS CloudFormation Guard and Open Policy Agent (OPA). By scanning templates during continuous integration builds before deployment, security teams automatically prevent insecure configurations—such as unencrypted EBS volumes or public S3 buckets—from ever reaching cloud environments.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Terraform state files contain sensitive plaintext secrets (like database passwords); the S3 state backend must be strictly encrypted and access-restricted.
- CDK requires a one-time "bootstrapping" process (cdk bootstrap) per account and Region to provision deployment S3 buckets and IAM roles.

## Remember
- CloudFormation uses native declarative YAML/JSON with managed cloud state.
- AWS CDK lets developers write real code that synthesizes into CloudFormation templates.
- Terraform provides multi-cloud declarative infrastructure using HCL and remote state files.
