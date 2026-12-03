---
slug: cloudformation-stacks
title: "CloudFormation stacks"
topic: infrastructure-as-code
kind: task
summary: "Deploy the café's template as a stack, preview every change with a change set, survive a failed update, find drift, and decide what deletion keeps."
goal: "Deploy and update a stack with change sets, explain rollback and stack statuses, detect drift, set DeletionPolicy, and share values with exports."
requires: [cloudformation-templates]
api: ["aws cloudformation deploy", "aws cloudformation describe-change-set", "aws cloudformation detect-stack-drift"]
aliases: [cloudformation-stacks-and-changesets]
tags: [cloudformation, stacks, change-sets, rollback, drift, deletion-policy]
related: [cloudformation-templates, aws-cdk, deployment-workflows, infrastructure-as-code]
---
## Why you need it

> **Key idea:** a **stack** is everything one template created, **managed as one unit**: created, updated and deleted together.

Lesson 18.2 wrote `cafe-storage.yaml`. A template on disk creates nothing; CloudFormation turns it
into a **stack**. From then on you don't touch the bucket or the table directly: you change the
file and update the stack. This lesson covers the habits that keep that safe: look before every
change, know what happens when something fails, and know what deleting the stack will take with
it.

## Deploying a stack

> **Key idea:** `aws cloudformation deploy` **creates** the stack the first time and **updates** it after that.

```bash
aws cloudformation deploy --stack-name cafe-storage \
  --template-file cafe-storage.yaml \
  --parameter-overrides Env=dev --tags Project=cafe
```

The command uploads the template, works out what to do and waits until the stack is done.
CloudFormation creates the resources in dependency order and records **stack events** for each
step. The stack's **status** tells you where it is: `CREATE_IN_PROGRESS`, then
`CREATE_COMPLETE`. `--tags` puts the tag on the stack and on every resource that supports tags.

Run the same command again with no changes, and nothing happens: deploying is idempotent.

## Change sets

> **Key idea:** a **change set** lists what an update **will** do, including **replacements**, before anything changes.

Every update can do one of three things to each resource: **Add**, **Modify** or **Remove**. A
modification can also **replace** the resource: create a new one and delete the old. For a database
table, replacement means an empty table. A **change set** shows all of it in advance:

- `Action`: `Add`, `Modify` or `Remove`.
- `Replacement`: `True`, `False` or `Conditional`.

`deploy` actually creates a change set and executes it at once. With `--no-execute-changeset`, it
stops after creating it, so you can read it and then execute it, or delete it. Make that a habit for
every stack holding data. A change set doesn't guarantee the update will succeed, but CloudFormation
checks common causes of failure while creating it.

## Rollback

> **Key idea:** when an operation fails, CloudFormation **rolls back** to the last working state, by default.

If a resource fails to create, for example because a bucket name is taken, CloudFormation deletes
what it had created so far and the stack ends in `ROLLBACK_COMPLETE`. A stack in that state can only
be deleted; fix the template and deploy again.

If an **update** fails, CloudFormation returns every resource to its previous configuration and the
stack ends in `UPDATE_ROLLBACK_COMPLETE`, still usable. For long stacks, you can instead choose to
**preserve successfully provisioned resources** (`--disable-rollback` on `deploy`), fix the cause
and retry from where it stopped.

## Drift detection

> **Key idea:** **drift detection** compares the stack's resources with the template and lists **what was changed by hand**.

Run drift detection on a stack and CloudFormation reports each resource as `IN_SYNC`, `MODIFIED`,
`DELETED` or `NOT_CHECKED` (types it can't check), and the stack as `DRIFTED` or `IN_SYNC`. For each
modified resource it shows the expected and actual value of each property. It checks only
properties set explicitly in the template, not defaults.

An ordinary change set compares the new template with the **previous template**, so redeploying
an unchanged file ignores drift. A **drift-aware change set** (`--deployment-mode REVERT_DRIFT`)
compares with the resources' **actual** state and sets drifted properties back to the template's
values. Or, if the hand-made change was right, put it into the template.

## What deletion keeps

> **Key idea:** **`DeletionPolicy`** decides what happens to a resource when the stack is deleted: **Delete**, **Retain** or **Snapshot**.

By default, deleting a stack deletes its resources. That's right for practice stacks, dangerous
for the café's real data. On any resource you can set:

- **`DeletionPolicy: Retain`** keeps the resource, now outside any stack, still costing money.
- **`DeletionPolicy: Snapshot`**, for resources that support it, such as RDS databases and EBS
  volumes, takes a snapshot before deleting. It's the default for `AWS::RDS::DBInstance`.
- **`RetainExceptOnCreate`** retains it, except when the stack's creation itself rolls back.

`UpdateReplacePolicy` does the same for the old resource when an update replaces it. A bucket must
also be empty to be deleted. On a production stack, turn on **termination protection** so that a
delete fails until someone turns it off.

> **You might think:** "Deleting the stack is a safe way to tidy up; it only removes the stack."
>
> **Actually:** without `Retain` or `Snapshot`, it deletes the table and everything in it. Retained
> resources stay behind and keep costing money until you delete them yourself.

## Exports and nested stacks

> **Key idea:** **exports** share outputs between stacks; **nested stacks** reuse templates inside a stack.

The café's network will change less often than its app, so it deserves its own stack. An output
with `Export: { Name: cafe-network-VpcId }` makes the VPC ID available to other stacks in the same
account and Region through `!ImportValue cafe-network-VpcId`. While another stack imports it, the
exporting stack can't change that value or be deleted. For other accounts or Regions,
CloudFormation now offers `Fn::GetStackOutput`.

A **nested stack** is a resource of type `AWS::CloudFormation::Stack` that points at another
template: one way to reuse a standard piece, such as a tagged, encrypted bucket, in many stacks.

## Try it

You need the AWS CLI signed in as your administrative user and `cafe-storage.yaml` from lesson 18.2.
An empty bucket and an on-demand table cost nearly nothing, and step 5 deletes them.

**Step 1. Deploy the `dev` stack** with the command from "Deploying a stack" above, then read the
outputs:

```bash
export AWS_REGION=eu-west-1
aws cloudformation describe-stacks --stack-name cafe-storage \
  --query 'Stacks[0].[StackStatus,Outputs]' --output json
```

**Step 2. A change, previewed.** In the table's properties, under `BillingMode`, add
`PointInTimeRecoverySpecification: { PointInTimeRecoveryEnabled: true }`, then:

```bash
aws cloudformation deploy --stack-name cafe-storage \
  --template-file cafe-storage.yaml --parameter-overrides Env=dev \
  --no-execute-changeset
CS=$(aws cloudformation list-change-sets --stack-name cafe-storage \
  --query 'Summaries[0].ChangeSetId' --output text)
aws cloudformation describe-change-set --change-set-name "$CS" \
  --query 'Changes[].ResourceChange.[Action,LogicalResourceId,Replacement]' \
  --output table
```

One row: `Modify`, `LoyaltyTable`, `False`. Turning on backups doesn't replace the table. Execute:

```bash
aws cloudformation execute-change-set --change-set-name "$CS"
aws cloudformation wait stack-update-complete --stack-name cafe-storage
```

**Step 3. Drift on purpose.** Suspend the bucket's versioning by hand, then detect drift:

```bash
BUCKET=$(aws cloudformation describe-stacks --stack-name cafe-storage \
  --query "Stacks[0].Outputs[?OutputKey=='PhotosBucketName'].OutputValue" --output text)
aws s3api put-bucket-versioning --bucket "$BUCKET" \
  --versioning-configuration Status=Suspended
aws cloudformation detect-stack-drift --stack-name cafe-storage
sleep 20
aws cloudformation describe-stack-resource-drifts --stack-name cafe-storage \
  --stack-resource-drift-status-filters MODIFIED \
  --query 'StackResourceDrifts[].PropertyDifferences[]' --output table
```

The table shows `VersioningConfiguration.Status`: expected `Enabled`, actual `Suspended`. If it's
empty, detection hasn't finished; wait and run the last command again.

**Step 4. Put it right** with a drift-aware change set. A plain `deploy` would report no changes,
because the template didn't change:

```bash
aws cloudformation create-change-set --stack-name cafe-storage \
  --change-set-name revert-drift --template-body file://cafe-storage.yaml \
  --parameters ParameterKey=Env,ParameterValue=dev \
  --deployment-mode REVERT_DRIFT
aws cloudformation wait change-set-create-complete \
  --stack-name cafe-storage --change-set-name revert-drift
aws cloudformation execute-change-set \
  --stack-name cafe-storage --change-set-name revert-drift
aws cloudformation wait stack-update-complete --stack-name cafe-storage
```

`aws s3api get-bucket-versioning --bucket "$BUCKET"` shows `Enabled` again.

**Step 5. Delete the stack.** The bucket is empty, so everything goes:

```bash
aws cloudformation delete-stack --stack-name cafe-storage
aws cloudformation wait stack-delete-complete --stack-name cafe-storage
```

## Common mistakes

- **Executing updates without reading the change set.** Look for `Replacement: True` on anything
  with data.
- **No `DeletionPolicy` on stateful resources in production.** One `delete-stack` empties them.
- **Fixing drift by redeploying the same file.** A plain change set compares templates only; use a
  drift-aware one.
- **Retrying a stack in `ROLLBACK_COMPLETE`.** Delete it first, then deploy again.
- **Exports for everything.** An imported export freezes that value; export only stable things.

## Recap

- A stack is the set of resources one template created; `deploy` creates or updates it.
- Change sets preview Add, Modify and Remove, and whether a resource will be replaced.
- Failures roll back by default; `ROLLBACK_COMPLETE` stacks can only be deleted.
- Drift detection lists properties changed outside CloudFormation; drift-aware change sets set
  them back.
- `DeletionPolicy` (Delete, Retain, Snapshot) decides what deletion keeps; exports share values
  between stacks.

**You now know how to change the café's infrastructure through CloudFormation, safely.** Next,
lesson 18.4 writes the same stack in TypeScript with the AWS CDK.
