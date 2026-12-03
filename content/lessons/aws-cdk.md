---
slug: aws-cdk
title: "AWS CDK"
topic: infrastructure-as-code
kind: task
summary: "The café's storage stack in TypeScript: CDK apps, stacks and constructs (L1, L2, L3), the template cdk synth writes, bootstrap, diff, deploy and destroy."
goal: "Build a CDK app in TypeScript, explain construct levels, read the synthesized CloudFormation, and bootstrap, diff, deploy and destroy a stack."
requires: [cloudformation-stacks]
api: ["cdk synth", "cdk bootstrap", "cdk deploy"]
aliases: []
tags: [cdk, typescript, constructs, cloudformation, synthesis, infrastructure-as-code]
related: [cloudformation-templates, cloudformation-stacks, infrastructure-as-code, github-actions-and-aws]
---
## Why you need it

> **Key idea:** the **CDK** lets you write infrastructure in a **programming language** and turns it into **CloudFormation**.

`cafe-storage.yaml` from lesson 18.2 is 32 lines for a bucket and a table. The café's whole app,
with a VPC, load balancer, Auto Scaling group, database and roles, runs to hundreds, much of it
repeated. Every bucket should be encrypted, versioned and HTTPS-only; in YAML, you copy those
lines each time and hope nobody forgets one.

The **AWS Cloud Development Kit** (CDK) lets you write the same infrastructure in TypeScript,
Python, Java, C# or Go. You get loops, functions, types and libraries, and your editor completes
property names. The CDK then **synthesizes** a CloudFormation template and deploys it as a stack,
so everything from lesson 18.3 still applies.

## Apps, stacks and constructs

> **Key idea:** an **app** contains **stacks**; a stack contains **constructs**; each construct becomes one or more **CloudFormation resources**.

- A CDK **app** is your program. Running it builds a tree of objects.
- Each **stack** in the app becomes one CloudFormation stack. The café's app has one:
  `CafeStorageStack`.
- A **construct** is a building block inside a stack. Constructs can contain other constructs.

The **AWS Construct Library** (`aws-cdk-lib`) offers constructs at three levels:

- **L1** constructs are generated from the CloudFormation resource specification and map one to
  one onto resource types, with the same properties. Their names start with `Cfn`, such as
  `CfnBucket`.
- **L2** constructs, such as `s3.Bucket`, also map to one resource but add sensible defaults and
  helper methods. Setting `enforceSSL: true` writes the HTTPS-only bucket policy from lesson 9.5
  for you.
- **L3** constructs, or **patterns**, combine many resources for one purpose. This one builds an
  ECS service on Fargate behind an ALB (chapter 14) in a few lines:

  ```text
  ApplicationLoadBalancedFargateService
  ```

## The café's stack

> **Key idea:** a stack is a **class**; each `new` inside it adds a construct with an **ID** that's unique in its scope.

`cdk init` creates the project. The stack lives in `lib/`:

```typescript
// cafe-cdk/lib/cafe-storage-stack.ts
import * as cdk from 'aws-cdk-lib/core';
import * as s3 from 'aws-cdk-lib/aws-s3';
import * as dynamodb from 'aws-cdk-lib/aws-dynamodb';
import { Construct } from 'constructs';

export class CafeStorageStack extends cdk.Stack {
  constructor(scope: Construct, id: string, props?: cdk.StackProps) {
    super(scope, id, props);
    const photos = new s3.Bucket(this, 'PhotosBucket', {
      versioned: true,
      enforceSSL: true,
      removalPolicy: cdk.RemovalPolicy.DESTROY, // practice only
    });
    const loyalty = new dynamodb.TableV2(this, 'LoyaltyTable', {
      tableName: 'cafe-loyalty-cdk',
      partitionKey: { name: 'customerId', type: dynamodb.AttributeType.STRING },
      sortKey: { name: 'visitedAt', type: dynamodb.AttributeType.STRING },
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });
    new cdk.CfnOutput(this, 'PhotosBucketName', { value: photos.bucketName });
    new cdk.CfnOutput(this, 'LoyaltyTableName', { value: loyalty.tableName });
  }
}
```

`TableV2` is the table construct the CDK's DynamoDB docs prefer for all new tables; it's billed on
demand unless you say otherwise. And the app, in `bin/`, creates the stack and tags everything:

```typescript
// cafe-cdk/bin/cafe-cdk.ts
import * as cdk from 'aws-cdk-lib/core';
import { CafeStorageStack } from '../lib/cafe-storage-stack';

const app = new cdk.App();
new CafeStorageStack(app, 'CafeStorageStack', {
  env: { region: 'eu-west-1' },
});
cdk.Tags.of(app).add('Project', 'cafe');
```

## Synthesis

> **Key idea:** **`cdk synth`** runs your program and writes the **CloudFormation template**; read it to see what you'll get.

`cdk synth` runs the app and writes the template to the `cdk.out` folder, printing it too. It needs
no AWS account. Reading it for the code above shows what the L2 constructs did:

- `PhotosBucket` became `AWS::S3::Bucket` **plus** an `AWS::S3::BucketPolicy` that denies any
  request without TLS (`aws:SecureTransport` is `false`): that's `enforceSSL`.
- `TableV2` became `AWS::DynamoDB::GlobalTable` with one replica in `eu-west-1`.
- Logical IDs got a hash suffix, such as `PhotosBucket2AC9D1F0`, made from the construct's path.
- Every resource got the `Project=cafe` tag.

> **You might think:** "The CDK follows CloudFormation's defaults."
>
> **Actually:** for stateful resources it does the **opposite**. CloudFormation deletes a resource
> with its stack unless told otherwise; the CDK's default **removal policy** is `RETAIN`, which
> becomes `DeletionPolicy: Retain`. That's why the practice stack above says `DESTROY`, and why a
> bucket must also be empty before it can be deleted.

## Bootstrap, diff, deploy, destroy

> **Key idea:** **bootstrap** once per account and Region; then **diff** before every **deploy**.

- **`cdk bootstrap`** prepares an **environment**, an account and Region, for the CDK. It deploys a
  stack named `CDKToolkit` with an S3 bucket and an ECR repository for files and images, and IAM
  roles the CDK deploys with. Each environment needs it once.
- **`cdk diff`** compares the app with the deployed stack, like a change set you can read in the
  terminal.
- **`cdk deploy`** synthesizes and deploys. By default it stops and asks before changes that
  **broaden** permissions or security group rules.
- **`cdk destroy`** deletes the stack.

## Try it

You need **Node.js 24**. Steps 1–3 need no AWS account and cost nothing. Steps 4–5 deploy to your
account; they use the same credentials as the AWS SDKs, and AWS's `aws login` docs describe a
`credential_process` workaround for tools that don't accept the login session yet.

**Step 1. A new CDK app.**

```bash
mkdir cafe-cdk && cd cafe-cdk
npx aws-cdk@latest init app --language typescript
```

`cdk init` uses the folder's name. It writes `bin/`, `lib/`, `cdk.json`, `package.json` with
`aws-cdk-lib` and the `aws-cdk` CLI, installs the packages and creates a Git repository.

**Step 2. The stack.** Replace `lib/cafe-cdk-stack.ts` with `lib/cafe-storage-stack.ts` from
above, and `bin/cafe-cdk.ts` with the app above. Delete the sample test in `test/`, which
imports the old stack.

**Step 3. Synthesize** and read the result:

```bash
npx cdk synth
```

Find the `AWS::S3::BucketPolicy` and `AWS::DynamoDB::GlobalTable` resources, and the
`DeletionPolicy: Delete` lines that `DESTROY` produced. Change one `DESTROY` to `RETAIN`, synthesize
again and watch it become `Retain`; then change it back.

**Step 4. Bootstrap, diff and deploy** to `eu-west-1`:

```bash
export AWS_REGION=eu-west-1
npx cdk bootstrap
npx cdk diff
npx cdk deploy
```

`deploy` prints the stack's outputs: the generated bucket name and `cafe-loyalty-cdk`.

**Step 5. Destroy.** The bucket is empty, so both resources go:

```bash
npx cdk destroy
```

The `CDKToolkit` stack stays for future deployments. Its bucket holds only small files; to remove
it entirely, empty that bucket and delete the stack in the CloudFormation console.

## Common mistakes

- **Not reading the synthesized template.** It's what actually deploys; `cdk synth` and `cdk diff`
  show it.
- **Deploying to an environment that isn't bootstrapped.** Run `cdk bootstrap` once per account and
  Region.
- **Expecting `cdk destroy` to delete data.** The default removal policy retains buckets and tables.
- **Changing a construct's ID.** The logical ID changes, so CloudFormation replaces the resource.
- **Mixing CDK and console changes.** Drift works exactly as in lesson 18.3.

## Recap

- The CDK writes infrastructure in TypeScript and other languages and synthesizes CloudFormation.
- Apps contain stacks; stacks contain constructs at three levels: L1 (`Cfn*`), L2 with defaults,
  L3 patterns.
- `cdk synth` writes the template; read it.
- The CDK retains stateful resources by default, the opposite of CloudFormation.
- Bootstrap each environment once, then `cdk diff` and `cdk deploy`; `cdk destroy` deletes the
  stack.

**You now know how to describe the café's infrastructure as code, in YAML or TypeScript.** Chapter
18 is done. Chapter 19 deploys it automatically from GitHub, starting with lesson 19.1: GitHub
Actions and AWS.
