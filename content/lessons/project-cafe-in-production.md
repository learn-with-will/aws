---
slug: project-cafe-in-production
title: "Project: the café in production"
topic: architecture
kind: build
summary: "The final project, part 2: CloudFront, an alarm, a budget and backups as code, a GitHub pipeline that deploys cafe-prod, then a Well-Architected review."
goal: "Add edge and operations stacks to cafe-prod, deploy it from GitHub through a CloudFormation service role, review it against the six pillars, and delete it all."
requires: [project-production-infrastructure, amazon-cloudfront, deployment-workflows, aws-well-architected-framework]
api: ["aws backup create-backup-vault", "aws cloudformation delete-stack", "aws backup delete-recovery-point"]
aliases: [three-tier-web-architecture, verifying-against-the-six-pillars]
tags: [project, cloudfront, backup, ci-cd, well-architected, production]
related: [project-production-infrastructure, aws-well-architected-framework, deployment-workflows, disaster-recovery-strategies]
---
## What you'll build

Lesson 24.3 left `cafe-prod` running: reliable, but reachable only over HTTP, unwatched, and
deployed from your laptop. This project adds the rest of the course to it:

```flow
gh: GitHub | workflow, reviewer @neutral
cfn: CloudFormation | cafe-cfn-role @primary
cdn: Edge | CloudFront, HTTPS @blue
ops: Ops | alarm, budget, backups @amber
dr: cafe-vault-dr | Frankfurt @green
gh -> cfn: cafe-deploy-role
cfn -> cdn: nested stack
cfn -> ops: nested stack
ops -> dr: daily copy
```

- **Edge:** a CloudFront distribution in front of the load balancer, with HTTPS for customers and
  the menu photos served straight from S3 through origin access control (lesson 20.2).
- **Ops:** an alarm on server errors that emails you (lesson 17.3), a monthly budget on the
  `Project=cafe` tag (lesson 5.2), and AWS Backup copying the database to Frankfurt every night
  (lesson 23.2).
- **A pipeline:** every push to `main` is tested, approved and deployed by GitHub Actions
  (chapter 19), through a **CloudFormation service role**.
- **A review** of the result against the six pillars (lesson 24.1), and the clean-up.

**Cost:** CloudFront, the alarm and the backups add little to lesson 24.3's bill. Delete it all
at the end.

## Steps

You need lesson 24.3's stack, its terminal and its `cafe-api` folder, now pushed to your GitHub
repository with lesson 19.2's `production` environment and reviewer. You also need lesson 19.1's
OIDC provider and `cafe-deploy-role`; if you deleted them, repeat its steps 3–5. The budget filters
on the `Project` cost allocation tag, so it must be active (lesson 22.2).

**Step 1. The vault in Frankfurt.** The backup copies need a vault in the other Region before the
plan can name it:

```bash
export AWS_REGION=eu-west-1
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
DR_VAULT=$(aws backup create-backup-vault --backup-vault-name cafe-vault-dr \
  --region eu-central-1 --query BackupVaultArn --output text)
```

**Step 2. The edge.** By default, requests go to the load balancer uncached, with all of the
viewer's headers and methods. Paths under `/menu/` come from the bucket and are cached:

```yaml
# infra/edge.yaml (part 1 of 2)
AWSTemplateFormatVersion: "2010-09-09"
Parameters:
  Photos: { Type: String }
  PhotosDomain: { Type: String }
  AlbDns: { Type: String }
Resources:
  Oac:
    Type: AWS::CloudFront::OriginAccessControl
    Properties:
      OriginAccessControlConfig:
        { Name: cafe-photos-oac, OriginAccessControlOriginType: s3, SigningBehavior: always, SigningProtocol: sigv4 }
  Cdn:
    Type: AWS::CloudFront::Distribution
    Properties:
      DistributionConfig:
        Enabled: true
        Origins:
          - { Id: api, DomainName: !Ref AlbDns, CustomOriginConfig: { OriginProtocolPolicy: http-only } }
          - Id: photos
            DomainName: !Ref PhotosDomain
            S3OriginConfig: { OriginAccessIdentity: "" }
            OriginAccessControlId: !GetAtt Oac.Id
        DefaultCacheBehavior:
          TargetOriginId: api
```

The bucket policy lets only this distribution read the photos:

```yaml
# infra/edge.yaml (part 2 of 2)
          ViewerProtocolPolicy: redirect-to-https
          AllowedMethods: [GET, HEAD, OPTIONS, PUT, POST, PATCH, DELETE]
          CachePolicyId: 4135ea2d-6df8-44a3-9df3-4b5a84be39ad # CachingDisabled
          OriginRequestPolicyId: 216adef6-5c7f-47e4-b989-5492eafa07d3 # AllViewer
        CacheBehaviors:
          - PathPattern: /menu/*
            TargetOriginId: photos
            ViewerProtocolPolicy: redirect-to-https
            CachePolicyId: 658327ea-f89d-4fab-a63d-7e88639e58f6 # CachingOptimized
  PhotosPolicy:
    Type: AWS::S3::BucketPolicy
    Properties:
      Bucket: !Ref Photos
      PolicyDocument:
        Version: "2012-10-17"
        Statement:
          - Effect: Allow
            Principal: { Service: cloudfront.amazonaws.com }
            Action: s3:GetObject
            Resource: !Sub arn:aws:s3:::${Photos}/menu/*
            Condition:
              StringEquals: { AWS:SourceArn: !Sub "arn:aws:cloudfront::${AWS::AccountId}:distribution/${Cdn}" }
Outputs:
  CdnUrl: { Value: !Sub "https://${Cdn.DomainName}" }
```

**Step 3. Operations.** The alarm fires on five or more server errors in five minutes. The budget
emails you when the month's forecast passes its limit:

```yaml
# infra/ops.yaml (part 1 of 3)
AWSTemplateFormatVersion: "2010-09-09"
Parameters:
  AlertEmail: { Type: String }
  AlbFullName: { Type: String }
  DbArn: { Type: String }
  DrVaultArn: { Type: String }
Resources:
  Alerts:
    Type: AWS::SNS::Topic
    Properties: { TopicName: cafe-alerts, Subscription: [{ Protocol: email, Endpoint: !Ref AlertEmail }] }
  Alb5xx:
    Type: AWS::CloudWatch::Alarm
    Properties:
      AlarmName: cafe-alb-5xx
      Namespace: AWS/ApplicationELB
      MetricName: HTTPCode_Target_5XX_Count
      Dimensions: [{ Name: LoadBalancer, Value: !Ref AlbFullName }]
      Statistic: Sum
      Period: 300
      EvaluationPeriods: 1
      Threshold: 5
      ComparisonOperator: GreaterThanOrEqualToThreshold
      TreatMissingData: notBreaching
      AlarmActions: [!Ref Alerts]
```

The vault keeps its recovery points even if the stack is deleted (`DeletionPolicy: Retain`):

```yaml
# infra/ops.yaml (part 2 of 3)
  Budget:
    Type: AWS::Budgets::Budget
    Properties:
      Budget:
        BudgetName: cafe-prod-monthly
        BudgetType: COST
        TimeUnit: MONTHLY
        BudgetLimit: { Amount: 50, Unit: USD }
        CostFilters: { TagKeyValue: ["user:Project$cafe"] }
      NotificationsWithSubscribers:
        - Notification: { NotificationType: FORECASTED, ComparisonOperator: GREATER_THAN, Threshold: 100 }
          Subscribers: [{ SubscriptionType: EMAIL, Address: !Ref AlertEmail }]
  Vault:
    Type: AWS::Backup::BackupVault
    DeletionPolicy: Retain
    UpdateReplacePolicy: Retain
    Properties: { BackupVaultName: cafe-vault }
  BackupRole:
    Type: AWS::IAM::Role
    Properties:
      RoleName: cafe-backup-role
      AssumeRolePolicyDocument:
        Version: "2012-10-17"
        Statement: [{ Effect: Allow, Principal: { Service: backup.amazonaws.com }, Action: sts:AssumeRole }]
```

The plan backs up the database at 03:00, keeps each recovery point 35 days, and copies it to
Frankfurt:

```yaml
# infra/ops.yaml (part 3 of 3)
      ManagedPolicyArns:
        - arn:aws:iam::aws:policy/service-role/AWSBackupServiceRolePolicyForBackup
        - arn:aws:iam::aws:policy/service-role/AWSBackupServiceRolePolicyForRestores
  Plan:
    Type: AWS::Backup::BackupPlan
    Properties:
      BackupPlan:
        BackupPlanName: cafe-daily
        BackupPlanRule:
          - RuleName: daily
            TargetBackupVault: !Ref Vault
            ScheduleExpression: cron(0 3 * * ? *)
            ScheduleExpressionTimezone: Europe/Dublin
            Lifecycle: { DeleteAfterDays: 35 }
            CopyActions: [{ DestinationBackupVaultArn: !Ref DrVaultArn, Lifecycle: { DeleteAfterDays: 35 } }]
  Selection:
    Type: AWS::Backup::BackupSelection
    Properties:
      BackupPlanId: !Ref Plan
      BackupSelection: { SelectionName: cafe-db, IamRoleArn: !GetAtt BackupRole.Arn, Resources: [!Ref DbArn] }
```

**Step 4. Wire them in,** then deploy with the two new parameters. Use your own email address, and
keep version `v2` so the instances aren't replaced:

```yaml
# infra/cafe-prod.yaml: add under Parameters
  AlertEmail: { Type: String }
  DrVaultArn: { Type: String }
# ...under Resources
  Edge:
    Type: AWS::CloudFormation::Stack
    Properties:
      TemplateURL: edge.yaml
      Tags: [{ Key: Project, Value: cafe }]
      Parameters:
        Photos: !GetAtt Data.Outputs.Photos
        PhotosDomain: !GetAtt Data.Outputs.PhotosDomain
        AlbDns: !GetAtt App.Outputs.AlbDns
  Ops:
    Type: AWS::CloudFormation::Stack
    Properties:
      TemplateURL: ops.yaml
      Tags: [{ Key: Project, Value: cafe }]
      Parameters:
        AlertEmail: !Ref AlertEmail
        AlbFullName: !GetAtt App.Outputs.AlbFullName
        DbArn: !GetAtt Data.Outputs.DbArn
        DrVaultArn: !Ref DrVaultArn
# ...and under Outputs
  CdnUrl: { Value: !GetAtt Edge.Outputs.CdnUrl }
```

```bash
./deploy.sh v2 AlertEmail=you@example.com DrVaultArn="$DR_VAULT"
```

AWS sends you an email from SNS: choose **Confirm subscription**, or the alarm can't reach you.
Later deploys don't repeat the two parameters: `deploy` keeps their previous values.

**Step 5. The pipeline's permissions.** In lesson 19.2, the deploy role needed permission for every
service in its template. Here it gets a **service role** instead: CloudFormation assumes
`cafe-cfn-role` to create the resources, and `cafe-deploy-role` may only start deployments of
stacks named `cafe-prod…` and pass that one role. CloudFormation's docs also recommend a service role
for long instance refreshes, which can outlast the caller's temporary credentials.

```yaml
# infra/github.yaml (part 1 of 2)
AWSTemplateFormatVersion: "2010-09-09"
Parameters:
  ReleaseBucket: { Type: String }
Resources:
  CfnRole:
    Type: AWS::IAM::Role
    Properties:
      RoleName: cafe-cfn-role
      AssumeRolePolicyDocument:
        Version: "2012-10-17"
        Statement: [{ Effect: Allow, Principal: { Service: cloudformation.amazonaws.com }, Action: sts:AssumeRole }]
      ManagedPolicyArns: [arn:aws:iam::aws:policy/AdministratorAccess]
```

```yaml
# infra/github.yaml (part 2 of 2)
  DeployPolicy:
    Type: AWS::IAM::Policy
    Properties:
      PolicyName: deploy-cafe-prod
      Roles: [cafe-deploy-role]
      PolicyDocument:
        Version: "2012-10-17"
        Statement:
          - Effect: Allow
            Action: cloudformation:*
            Resource: !Sub arn:aws:cloudformation:${AWS::Region}:${AWS::AccountId}:stack/cafe-prod*
          - { Effect: Allow, Action: cloudformation:GetTemplateSummary, Resource: "*" }
          - { Effect: Allow, Action: iam:PassRole, Resource: !GetAtt CfnRole.Arn }
          - { Effect: Allow, Action: [s3:GetObject, s3:PutObject], Resource: !Sub "arn:aws:s3:::${ReleaseBucket}/*" }
          - { Effect: Allow, Action: s3:ListBucket, Resource: !Sub "arn:aws:s3:::${ReleaseBucket}" }
Outputs:
  CfnRoleArn: { Value: !GetAtt CfnRole.Arn }
```

```bash
aws cloudformation deploy --stack-name cafe-github --template-file infra/github.yaml \
  --capabilities CAPABILITY_NAMED_IAM --tags Project=cafe \
  --parameter-overrides ReleaseBucket="cafe-release-$ACCOUNT_ID"
```

**Step 6. The workflow.** Replace lesson 19.2's `.github/workflows/deploy.yml` with this one, with
your account ID in both ARNs. Each push becomes a release named after its commit:

```yaml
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
    env: { CFN_ROLE_ARN: "arn:aws:iam::111122223333:role/cafe-cfn-role" }
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with: { node-version: 24 }
      - uses: aws-actions/configure-aws-credentials@v6
        with: { role-to-assume: "arn:aws:iam::111122223333:role/cafe-deploy-role", aws-region: eu-west-1 }
      - run: bash deploy.sh "$GITHUB_SHA"
```

Commit `infra/`, `deploy.sh`, the workflow, `package-lock.json` and `eu-west-1-bundle.pem`; push
to `main`, and approve the deployment when GitHub asks.

## Check your work

**Customers get HTTPS,** and the photos come from S3 through CloudFront only:

```bash
CDN=$(aws cloudformation describe-stacks --stack-name cafe-prod \
  --query "Stacks[0].Outputs[?OutputKey=='CdnUrl'].OutputValue" --output text)
curl "$CDN/menu"
curl -o cdn.jpg -w '%{http_code} %{content_type}\n' "$CDN/menu/latte.jpg"
curl -s -o /dev/null -w '%{http_code}\n' "https://$PHOTOS.s3.eu-west-1.amazonaws.com/menu/latte.jpg"
```

The menu arrives over HTTPS, the photo answers `200 image/jpeg`, and the bucket's own address
answers `403`.

**Operations are watching:**

```bash
aws cloudwatch describe-alarms --alarm-names cafe-alb-5xx \
  --query 'MetricAlarms[0].StateValue' --output text
aws budgets describe-budget --account-id "$ACCOUNT_ID" --budget-name cafe-prod-monthly \
  --query 'Budget.BudgetLimit'
aws backup list-recovery-points-by-backup-vault --backup-vault-name cafe-vault-dr \
  --region eu-central-1 --query 'RecoveryPoints[].CreationDate'
```

The alarm is `OK` (or `INSUFFICIENT_DATA` before any traffic), and the budget shows its limit. The
day after, the last command lists a copy of the night's backup in Frankfurt.

**The pipeline deploys.** In the **Actions** tab, the run shows `test`, then `deploy` waiting for
approval, then success. The stack now records the service role:
`aws cloudformation describe-stacks --stack-name cafe-prod --query 'Stacks[0].RoleARN'` prints the
ARN of `cafe-cfn-role`.

**If something fails:** an `AccessDenied` in the workflow names the missing action (lesson 12.3);
a `Not authorized to perform sts:AssumeRoleWithWebIdentity` means the `sub` doesn't match lesson
19.1's trust policy. A budget that stays at zero usually means the `Project` tag isn't active yet.

**A Well-Architected review.** The six pillars of lesson 24.1, applied to what you built:

| Pillar | What the café has |
|---|---|
| Operational excellence | Templates, a pipeline, an alarm |
| Security | No keys or passwords in code; HTTPS |
| Reliability | Two zones, Multi-AZ, backups abroad |
| Performance efficiency | Auto Scaling, CloudFront |
| Cost optimization | Tags, a budget, small instances |
| Sustainability | Scales in to two when quiet |

And what's still open, which is normal for a small business:

- **Reliability:** one NAT gateway is still a single point of failure (lesson 23.1). In Frankfurt
  there are only backups: backup and restore, not lesson 23.3's pilot light.
- **Security:** CloudFront talks HTTP to the load balancer, which also accepts requests from
  anyone who finds its address. `cafe-cfn-role` has `AdministratorAccess`: narrow it, and turn on
  the threat detection of lesson 21.3.
- **Cost:** once the café is sure of its size, a Savings Plan covers the steady instances (lesson
  22.2); Compute Optimizer checks their size.
- **Operations:** one alarm on errors; no alarm on latency or the database, and no tracing (17.4).

In the console, open the **AWS Well-Architected Tool**, define a workload `cafe-prod`, answer the
Framework lens's questions with this list in mind, and save a milestone. Its improvement plan
puts the high risks first.

**It's gone when you're done.** Delete `cafe-prod` **before** `cafe-github`: CloudFormation deletes
the stack with `cafe-cfn-role`, so that role must still exist. Empty the photos bucket first:

```bash
aws s3 rm "s3://$PHOTOS" --recursive
aws cloudformation delete-stack --stack-name cafe-prod
aws cloudformation wait stack-delete-complete --stack-name cafe-prod
aws cloudformation delete-stack --stack-name cafe-github
for s in $(aws rds describe-db-snapshots --db-instance-identifier cafe-db \
    --snapshot-type manual --query 'DBSnapshots[].DBSnapshotIdentifier' --output text); do
  aws rds delete-db-snapshot --db-snapshot-identifier "$s"; done
aws s3 rb "s3://cafe-release-$ACCOUNT_ID" --force
```

The loop deletes the final snapshot that `DeletionPolicy: Snapshot` kept. The two vaults stayed
too; empty them, then delete them. If a vault isn't empty yet, wait a minute and run its line again:

```bash
empty_vault() {
  for rp in $(aws backup list-recovery-points-by-backup-vault --region "$1" \
      --backup-vault-name "$2" --query 'RecoveryPoints[].RecoveryPointArn' --output text); do
    aws backup delete-recovery-point --region "$1" --backup-vault-name "$2" \
      --recovery-point-arn "$rp"; done; }
empty_vault eu-west-1 cafe-vault; empty_vault eu-central-1 cafe-vault-dr
aws backup delete-backup-vault --backup-vault-name cafe-vault
aws backup delete-backup-vault --backup-vault-name cafe-vault-dr --region eu-central-1
```

Lesson 19.1's role and OIDC provider remain; that lesson shows how to delete them. Delete the workload in the
Well-Architected Tool if you don't want to keep the review.

## Recap

- Nested stacks added CloudFront, an alarm, a budget and cross-Region backups to `cafe-prod`.
- CloudFront gives customers HTTPS and serves the photos from a private bucket.
- A CloudFormation service role lets the pipeline's own role stay small: deploy one stack, pass
  one role.
- A Well-Architected review lists what's done and what's still a risk, pillar by pillar.
- Retained resources, such as vaults and final snapshots, need their own clean-up.

**You've finished the course.** The café went from a server in a cupboard to a production app on
AWS, built from code, deployed by a pipeline, watched, backed up and reviewed. Keep the habits:
tag everything, automate everything, and delete what you don't use.
