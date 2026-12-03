---
slug: cloudformation-templates
title: "CloudFormation templates"
topic: infrastructure-as-code
kind: task
summary: "The café's photos bucket and loyalty table as a CloudFormation template: sections, resources, parameters, !Ref, !GetAtt, !Sub, outputs and cfn-lint."
goal: "Write a CloudFormation template with parameters, resources and outputs, use Ref, GetAtt and Sub, and check it with cfn-lint before deploying."
requires: [infrastructure-as-code, s3-buckets-and-objects]
api: ["aws cloudformation validate-template"]
aliases: []
tags: [cloudformation, templates, yaml, intrinsic-functions, cfn-lint, infrastructure-as-code]
related: [infrastructure-as-code, cloudformation-stacks, aws-cdk, dynamodb-tables]
---
## Why you need it

> **Key idea:** a **template** is the file CloudFormation reads: **what** resources to create, with **which** settings.

Lesson 18.1 explained why the café should describe its infrastructure in files. This lesson writes
the first file: the storage that every environment needs, a versioned bucket for menu photos and
the DynamoDB table that keeps loyalty stamps (chapter 15). The same file will create a `dev` copy
and a `prod` copy, which is exactly what the commands in Track 2 couldn't do.

## The sections

> **Key idea:** only **`Resources`** is required; the other sections make the template **reusable** and **useful**.

A CloudFormation template is a YAML or JSON document with up to ten top-level sections. The ones
you'll use most:

| Section | Holds |
|---|---|
| Format version | Always `"2010-09-09"` |
| `Description` | A sentence about the template |
| `Parameters` | Values you pass in at deployment |
| `Conditions` | Resources only some environments get |
| `Resources` | The resources: the only required section |
| `Outputs` | Values to show or share after deployment |

YAML is easier to read and allows comments, so the café uses it. Indentation matters: two spaces
per level, never tabs.

## Resources

> **Key idea:** each resource has a **logical ID**, a **type** and **properties**; leave out the name and CloudFormation **generates** one.

```yaml
# cafe-iac/cafe-storage.yaml
AWSTemplateFormatVersion: "2010-09-09"
Description: Corner Cafe storage - menu photos bucket and loyalty table
Parameters:
  Env:
    Type: String
    AllowedValues: [dev, prod]
    Default: dev
Resources:
  PhotosBucket:
    Type: AWS::S3::Bucket
    Properties:
      VersioningConfiguration: { Status: Enabled }
      Tags: [{ Key: Project, Value: cafe }]
```

- `PhotosBucket` is the **logical ID**: the resource's name inside the template, used to refer to
  it.
- `Type` names the resource type, `AWS::Service::Resource`. The CloudFormation Template Reference
  lists every type and property.
- `Properties` are the settings. Leave a property out and the service's default applies.

There's no `BucketName`. CloudFormation then generates a unique **physical name**, so the `dev`
and `prod` copies don't collide, and so it can replace the bucket if a change requires it. AWS's
reference warns that with a fixed name, updates that require replacement aren't possible.

## Parameters and intrinsic functions

> **Key idea:** **intrinsic functions** connect the parts: **`!Ref`** a parameter or resource, **`!GetAtt`** an attribute, **`!Sub`** into a string.

The parameter `Env` accepts `dev` or `prod`, defaulting to `dev`. Values flow through the
template with **intrinsic functions**, written in YAML's short form with `!`:

- **`!Ref Env`** returns the parameter's value. `!Ref` on a resource returns its main identifier:
  for a bucket the bucket name, for a table the table name.
- **`!GetAtt PhotosBucket.Arn`** returns another **attribute** of a resource, here its ARN.
- **`!Sub cafe-loyalty-${Env}`** substitutes values into a string. It also knows **pseudo
  parameters** such as `${AWS::AccountId}`, `${AWS::Region}` and `${AWS::StackName}`.

The long form, `Fn::GetAtt: [PhotosBucket, Arn]`, means the same and is what JSON templates use.
The rest of the file:

```yaml
# cafe-iac/cafe-storage.yaml (continued)
  LoyaltyTable:
    Type: AWS::DynamoDB::Table
    Properties:
      TableName: !Sub cafe-loyalty-${Env}
      BillingMode: PAY_PER_REQUEST
      AttributeDefinitions:
        - { AttributeName: customerId, AttributeType: S }
        - { AttributeName: visitedAt, AttributeType: S }
      KeySchema:
        - { AttributeName: customerId, KeyType: HASH }
        - { AttributeName: visitedAt, KeyType: RANGE }
      Tags: [{ Key: Project, Value: cafe }]
Outputs:
  PhotosBucketName:
    Value: !Ref PhotosBucket
  PhotosBucketArn:
    Value: !GetAtt PhotosBucket.Arn
  LoyaltyTableName:
    Value: !Ref LoyaltyTable
```

The table mirrors the loyalty table from chapter 15: a customer ID as partition key, the visit's
time as sort key, and on-demand capacity. Its name includes the environment, so `dev` and `prod`
tables can live side by side. CloudFormation sees that the table and the bucket don't refer to each
other, so it creates them in parallel; when one resource refers to another with `!Ref` or
`!GetAtt`, it waits for that one first.

## Outputs

> **Key idea:** **outputs** hand values to **people** and to **other stacks**.

After deployment, the outputs show the generated bucket name and ARN, so nobody has to look them up.
An output can also be **exported** under a name and imported by another stack with
`!ImportValue`, which is how a network stack can share its VPC ID (lesson 18.3).

> **You might think:** "If CloudFormation accepts the template, it's correct."
>
> **Actually:** `validate-template` checks only that the file is valid JSON or YAML with a
> template's shape. A misspelled property value fails only during deployment, halfway through.
> Lint first.

## Checking with cfn-lint

> **Key idea:** **cfn-lint** checks types, properties and values against AWS's resource specifications **before** you deploy.

**cfn-lint** is AWS's open-source linter for CloudFormation templates. It knows every resource type
and its allowed property values, and reports mistakes with a code and a line number. Editors such as
VS Code can run it as you type.

## Try it

You need Python 3 for cfn-lint, and the AWS CLI. Nothing here creates resources, so it's free;
lesson 18.3 deploys the template.

**Step 1. Save the template.** Put both blocks above into one file, `cafe-iac/cafe-storage.yaml`:
the second continues the first.

**Step 2. Lint it.** Install cfn-lint and check the template for the café's Region:

```bash
python3 -m pip install cfn-lint
cfn-lint --regions eu-west-1 -- cafe-storage.yaml
```

No output and exit code 0 mean no problems found.

**Step 3. Make a mistake on purpose.** Change `PAY_PER_REQUEST` to `ON_DEMAND`, the word the
console uses, and lint again:

```text
E3030 'ON_DEMAND' is not one of ['PAY_PER_REQUEST', 'PROVISIONED']
cafe-storage.yaml:18:7
```

cfn-lint also reports `E3639`: without on-demand billing, the table would need provisioned
throughput. Change it back.

**Step 4. Ask CloudFormation.** `validate-template` needs credentials but creates nothing; it
returns the parameters and the description:

```bash
export AWS_REGION=eu-west-1
aws cloudformation validate-template \
  --template-body file://cafe-storage.yaml
```

## Common mistakes

- **Tabs or uneven indentation.** YAML treats them as structure errors.
- **Fixed names everywhere.** They block replacement and a second copy of the stack.
- **Relying on `validate-template`.** It checks the shape, not the values; run cfn-lint.
- **Hard-coded account IDs and Regions.** Use pseudo parameters such as `${AWS::AccountId}`.
- **Secrets as parameter defaults.** They end up in Git; lesson 13.1 shows the alternatives.

## Recap

- A template's only required section is `Resources`; parameters, conditions and outputs make it
  reusable.
- Each resource has a logical ID, a type and properties; without a name, CloudFormation generates
  one.
- `!Ref`, `!GetAtt` and `!Sub` connect parameters, resources and strings; references also set the
  creation order.
- Outputs show values after deployment and can be exported to other stacks.
- cfn-lint catches wrong types, properties and values before deployment.

**You now know how to describe the café's storage in a CloudFormation template.** Next, lesson 18.3
deploys it as a stack and changes it safely.
