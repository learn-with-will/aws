---
slug: cloudformation-templates
title: "CloudFormation Template Structure"
topic: observability-and-iac
kind: api
summary: "Structure declarative templates with Parameters, Resources, Outputs, and intrinsic functions in YAML."
tags: ['cloudformation', 'yaml', 'templates', 'resources']
related: ['iac-principles-and-benefits', 'cloudformation-stacks-and-changesets', 'comparing-iac-tools']
---

> **In one line:** CloudFormation templates declare AWS infrastructure in YAML or JSON through Parameters, Resources, and Outputs.

## The idea
**AWS CloudFormation** is AWS's native Infrastructure as Code service. You author templates in YAML or JSON, and CloudFormation provisions and configures the declared resources in the correct dependency order.

A standard CloudFormation template includes five primary sections:
- **`AWSTemplateFormatVersion`:** Must be specified as `"2010-09-09"`.
- **`Description`:** A text string describing the template purpose.
- **`Parameters`:** Input values passed to the template at launch time (e.g. selecting `t4g.micro` for dev and `c6g.xlarge` for prod) to make templates reusable.
- **`Resources` (Mandatory):** The actual AWS resources to provision (EC2 instances, S3 buckets, VPCs). Each resource specifies a `Type` (e.g. `AWS::S3::Bucket`) and `Properties`.
- **`Outputs`:** Return values exported from the template (e.g. the DNS name of an ALB or the ID of a VPC) to be viewed in the console or imported by other stacks.
- **Intrinsic Functions:** Built-in functions like `!Ref` (references a parameter or resource ID) and `!Sub` (interpolates variables into strings).

## See it
```yaml
AWSTemplateFormatVersion: "2010-09-09"
Description: "Production S3 Bucket with Encryption"

Parameters:
  BucketPrefix:
    Type: String
    Default: "analytics-data"

Resources:
  EncryptedStorageBucket:
    Type: AWS::S3::Bucket
    Properties:
      BucketName: !Sub "${BucketPrefix}-${AWS::AccountId}-${AWS::Region}"
      VersioningConfiguration:
        Status: Enabled
      BucketEncryption:
        ServerSideEncryptionConfiguration:
          - ServerSideEncryptionByDefault:
              SSEAlgorithm: AES256

Outputs:
  BucketArn:
    Value: !GetAtt EncryptedStorageBucket.Arn
```

> **Tip:** Run `aws cloudformation validate-template` and lint your templates with `cfn-lint` in CI pipelines before submitting pull requests.

## Go deeper
CloudFormation automatically generates a Directed Acyclic Graph (DAG) of your resources. If Resource B uses `!Ref ResourceA`, CloudFormation automatically knows to create Resource A first, wait for it to reach a successful ready state, and then provision Resource B, parallelizing independent resources.

Modern Infrastructure as Code pipelines enforce Automated Policy as Code using tools like AWS CloudFormation Guard and Open Policy Agent (OPA). By scanning templates during continuous integration builds before deployment, security teams automatically prevent insecure configurations—such as unencrypted EBS volumes or public S3 buckets—from ever reaching cloud environments.

## Watch out
- The only strictly mandatory section in a CloudFormation template is Resources; all other sections are optional.
- Deleting a resource from a template and updating the stack will cause CloudFormation to delete the live resource in AWS.

## Remember
- CloudFormation templates are authored in declarative YAML or JSON format.
- The Resources section is the only mandatory section and defines the AWS infrastructure.
- Intrinsic functions like !Ref and !Sub dynamically link parameters and resources together.
