---
slug: deployment-workflows
title: "Deployment workflows"
topic: ci-cd
kind: task
summary: "A GitHub workflow that tests every push, waits for a reviewer, then deploys a CloudFormation stack and the café API's release with the OIDC role."
goal: "Give the deploy role least-privilege permissions, write a test-then-deploy workflow, and protect the production environment with required reviewers."
requires: [github-actions-and-aws, project-ordering-app]
api: ["aws iam put-role-policy", "aws cloudformation deploy", "aws autoscaling start-instance-refresh"]
aliases: []
tags: [ci-cd, github-actions, deployments, environments, cloudformation]
related: [github-actions-and-aws, cloudformation-stacks, auto-scaling-groups, least-privilege]
---
## Why you need it

> **Key idea:** every push is **tested**; only tested code reaches production, and only after a **person approves**.

Lesson 19.1 connected a GitHub workflow to AWS with `cafe-deploy-role`. The role can't do anything
yet, and the workflow only prints who it is. Now the café's repository gets a real pipeline: test
every push to `main`, then, after the owner approves, update the AWS resources and roll out the new
API release.

## The pipeline

> **Key idea:** two **jobs**: `test` runs on every push; `deploy` **needs** it and waits for the **production** environment's reviewer.

```flow
push: Push to main | GitHub @neutral
test: test job | npm ci, npm test @blue
ok: Approval | production reviewer @amber
stack: Stack | cloudformation deploy @primary
rel: Release | S3, instance refresh @green
push -> test
test -> ok
ok -> stack
stack -> rel
```

The deploy job does two things, in this order:

1. **The infrastructure.** `aws cloudformation deploy` creates or updates a **stack**: AWS resources
   described in a template file, kept in the repository next to the code. Chapter 18 explains
   templates and stacks; here a small stand-in template creates the bucket that holds API
   releases.
2. **The application.** The job packages the API with its libraries, as in lesson 13.3, uploads the
   package to that bucket and starts an **instance refresh** (lesson 7.3), so the Auto Scaling group
   replaces its instances and each new one loads the new release at boot.

Infrastructure goes first, because a new release may depend on a new resource.

## The files

> **Key idea:** the workflow says **when** and **where**; a script in the repository says **what**.

The stand-in template, in the repository at `infra/cafe-release.yaml`:

```yaml
# infra/cafe-release.yaml: a stand-in stack, the bucket for API releases
AWSTemplateFormatVersion: "2010-09-09"
Description: Corner Cafe release bucket
Resources:
  ReleaseBucket:
    Type: AWS::S3::Bucket
    Properties:
      BucketName: !Sub "cafe-release-${AWS::AccountId}"
      PublicAccessBlockConfiguration:
        BlockPublicAcls: true
        BlockPublicPolicy: true
        IgnorePublicAcls: true
        RestrictPublicBuckets: true
      Tags:
        - Key: Project
          Value: cafe
Outputs:
  BucketName:
    Value: !Ref ReleaseBucket
```

The deployment steps live in a script, so you can read and test them without GitHub:

```bash
#!/bin/bash
# deploy.sh: the stack first, then the release
set -euo pipefail
aws cloudformation deploy --stack-name cafe-release \
  --template-file infra/cafe-release.yaml \
  --tags Project=cafe --no-fail-on-empty-changeset
BUCKET=$(aws cloudformation describe-stacks --stack-name cafe-release \
  --query "Stacks[0].Outputs[?OutputKey=='BucketName'].OutputValue" --output text)
npm ci --omit=dev
tar -czf /tmp/cafe-api.tgz --exclude=.git .
aws s3 cp /tmp/cafe-api.tgz "s3://$BUCKET/app/cafe-api-$GITHUB_SHA.tgz"
aws s3 cp /tmp/cafe-api.tgz "s3://$BUCKET/app/cafe-api.tgz"
ASG_COUNT=$(aws autoscaling describe-auto-scaling-groups \
  --auto-scaling-group-names cafe-api-asg \
  --query 'length(AutoScalingGroups)' --output text)
if [ "$ASG_COUNT" = "1" ]; then
  aws autoscaling start-instance-refresh --auto-scaling-group-name cafe-api-asg
else
  echo "No cafe-api-asg in this account: release uploaded, nothing to refresh."
fi
```

`--no-fail-on-empty-changeset` lets a push that doesn't change the template succeed. Each release
is also kept under its commit ID (`$GITHUB_SHA`), so you can go back to an earlier one. If the
café's group isn't running (lesson 13.3 deleted it), the script uploads the release and stops.

And the workflow:

```yaml
# .github/workflows/deploy.yml
name: deploy
on: { push: { branches: [main] } }
permissions:
  id-token: write
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with: { node-version: 24 }
      - run: npm ci && npm run test --if-present
  deploy:
    needs: test
    runs-on: ubuntu-latest
    environment: production
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with: { node-version: 24 }
      - uses: aws-actions/configure-aws-credentials@v6
        with: { role-to-assume: "arn:aws:iam::111122223333:role/cafe-deploy-role", aws-region: eu-west-1 }
      - run: bash deploy.sh
```

Only the `deploy` job references `production`, so only its token's `sub` matches the trust policy
from lesson 19.1. The `test` job can't assume the role at all, even if someone changes the tests.

## Permissions for the role

> **Key idea:** the role may change **its own stack** and **its own bucket**, and nothing else.

Unless you give CloudFormation a service role of its own, it creates resources with the
permissions of whoever deploys the stack, so the role needs both CloudFormation actions and the actions of the resources in the template. CloudFormation's
docs say so directly: users who create or delete stacks need permissions for the services their
templates describe.

```json
// deploy-policy.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "cloudformation:*",
      "Resource": "arn:aws:cloudformation:eu-west-1:111122223333:stack/cafe-release/*"
    },
    {
      "Effect": "Allow",
      "Action": "s3:*",
      "Resource": ["arn:aws:s3:::cafe-release-111122223333", "arn:aws:s3:::cafe-release-111122223333/*"]
    },
    {
      "Effect": "Allow",
      "Action": ["autoscaling:DescribeAutoScalingGroups", "autoscaling:StartInstanceRefresh"],
      "Resource": "*"
    }
  ]
}
```

`s3:*` on one bucket is broad but contained. When the stack grows, so does this policy; if a step
fails with `AccessDenied`, the message names the missing action (lesson 12.3).

## Required reviewers

> **Key idea:** a **protection rule** on the environment makes every deployment wait for a **person**.

A GitHub **environment** can have **required reviewers**: up to six people or teams, any one of
whom must approve before a job that references the environment starts. Turn on **Prevent
self-review** too, so the person who pushed can't approve their own change. A **deployment branches**
rule can limit the environment to `main`.

On GitHub's Free, Pro and Team plans, required reviewers work only in **public** repositories. In a
private repository on those plans, the approval step isn't available; the OIDC role still protects
AWS, but nobody reviews the deployment.

> **You might think:** "The approval is the security; the role can be broad."
>
> **Actually:** the reviewer checks *what* is deployed; the role limits *what a deployment can do*.
> A mistake in a template that slips past review can still only touch the café's stack and bucket.

## Try it

You need lesson 19.1's role and environment, and your repository holding the café API from lesson
13.3 (`server.js`, `db.js`, `package.json`). **Cost:** the bucket's storage and requests are small;
GitHub Actions minutes come from your GitHub plan.

**Step 1. The role's permissions.** Save `deploy-policy.json` with your account ID, then:

```bash
export AWS_REGION=eu-west-1
aws iam put-role-policy \
  --role-name cafe-deploy-role \
  --policy-name deploy-cafe-release \
  --policy-document file://deploy-policy.json
```

**Step 2. The reviewer.** In the repository's **Settings**, **Environments**, `production`, tick
**Required reviewers**, add yourself, and save. (Leave **Prevent self-review** off for this test,
since you're the only reviewer.)

**Step 3. The files.** Add `infra/cafe-release.yaml`, `deploy.sh` and
`.github/workflows/deploy.yml` with your account ID, then commit and push to `main`.

**Step 4. Watch and approve.** In the **Actions** tab, the `deploy` run shows `test` passing and
`deploy` **waiting**. Choose **Review deployments**, tick `production` and **Approve and deploy**.

**Step 5. Check.**

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
aws cloudformation describe-stacks --stack-name cafe-release \
  --query 'Stacks[0].StackStatus' --output text
aws s3 ls "s3://cafe-release-$ACCOUNT/app/"
```

The stack shows `CREATE_COMPLETE` and the bucket holds two packages. Push a small change: a new run
starts, and the stack step reports no changes.

**Step 6. Clean up.** CloudFormation can't delete a bucket that still holds objects, so empty it
first:

```bash
aws s3 rm "s3://cafe-release-$ACCOUNT" --recursive
aws cloudformation delete-stack --stack-name cafe-release
aws cloudformation wait stack-delete-complete --stack-name cafe-release
```

Disable or delete the workflow file too, so the next push doesn't create the stack again.

## Common mistakes

- **Deploying the app before its infrastructure.** Update the stack first.
- **`environment:` on every job.** Only the job that deploys should match the role's `sub`.
- **A role with `AdministratorAccess` "for now".** Scope it to the stack and its resources.
- **Expecting reviewers on a private repository on the Free plan.** Check what your plan offers.

## Recap

- The `test` job runs on every push; `deploy` needs it and waits for the environment's reviewers.
- The deploy job updates the CloudFormation stack, then uploads the release and refreshes the
  Auto Scaling group.
- The role's permissions cover CloudFormation and the resources its template creates, nothing more.
- Required reviewers, self-review prevention and deployment branches protect `production`.

**You now know how the café deploys from GitHub, with a review before production.** Next, chapter
20 gives the café its own domain name: lesson 20.1 covers Amazon Route 53.
