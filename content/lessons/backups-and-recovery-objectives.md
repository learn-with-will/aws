---
slug: backups-and-recovery-objectives
title: "Backups and recovery objectives"
topic: reliability
kind: task
summary: "Decide how much data and time the café can lose (RPO and RTO), then back up with AWS Backup: a vault, a daily plan, a copy in another Region, a restore drill."
goal: "Define RPO and RTO, create an AWS Backup vault, plan and tag-based selection with a cross-Region copy, then back up and restore a volume as a drill."
requires: [high-availability, rds-availability-and-backups, iam-roles]
api: ["aws backup create-backup-plan", "aws backup start-backup-job", "aws backup start-restore-job"]
aliases: [rto-and-rpo-metrics]
tags: [backup, aws-backup, rto, rpo, restore, cross-region]
related: [rds-availability-and-backups, versioning-and-object-lock, disaster-recovery-strategies, high-availability]
---
## Why you need it

> **Key idea:** redundancy copies **mistakes** too; only a **backup** lets you go back in time.

Multi-AZ (lesson 10.3) protects the café from a failed server. It doesn't protect it from a bad
`DELETE FROM orders`: the standby receives the delete a moment later. Ransomware, a broken
migration or a deleted bucket are the same story. For those, you need copies from *before* the
problem, kept somewhere the problem can't reach, and you need to know they can be restored.

Before choosing tools, the café decides how much it can afford to lose.

## RPO and RTO

> **Key idea:** **RPO** is how much **data** you can lose; **RTO** is how long you can be **down**.

AWS's disaster recovery guidance names two objectives, both set by the business, not by AWS:

- **Recovery point objective (RPO):** the maximum acceptable time since the last recovery point;
  in other words, how much recent data you can afford to lose.
- **Recovery time objective (RTO):** the maximum acceptable delay between the interruption of
  service and its restoration.

```sequence
@steps
actor b: Last backup | 03:00 @neutral
actor d: Disaster | 11:40 @red
actor r: Recovered | 12:30 @green
b -> d: RPO: data since 03:00 is at risk
d -> r: RTO: 50 minutes without orders
```

For the café: losing a whole morning of orders is not acceptable, so the database needs an RPO of
minutes. RDS point-in-time restore gives that (lesson 10.3). An hour without online orders is
painful but survivable, so the RTO is one hour. Menu photos change rarely; a daily backup is
plenty. Smaller numbers cost more: more frequent copies, more standby capacity, more practice.

## AWS Backup

> **Key idea:** **AWS Backup** runs **plans** that copy tagged resources into **vaults**, on a schedule, across Regions.

Each service has its own backups: EBS snapshots, RDS snapshots, DynamoDB backups. **AWS Backup**
manages them from one place, across services and accounts:

- A **backup vault** is a container for **recovery points** (the backups), encrypted with a KMS key.
- A **backup plan** holds **rules**: how often to back up, in which start window, into which vault,
  how long to keep each recovery point, and where to **copy** it.
- A **resource assignment** (backup selection) says what the plan protects, for example every
  volume and database tagged `Project=cafe`. It uses an IAM role that AWS Backup assumes.

A copy in **another Region** protects against losing the whole Region (lesson 23.3). **AWS Backup
Vault Lock** can stop anyone, the root user included, from deleting recovery points before they
expire: in **governance mode** users with the right permissions can remove the lock; in
**compliance mode** nobody can once its grace time is over. And **restore testing** restores
backups on a schedule to prove they work.

## Try it

A backup drill on a small EBS volume: back it up, restore it in another zone, and set up the daily
plan. You need the CLI signed in as your administrative user. Snapshot storage is charged, a tiny
amount for 1 GiB; the last step deletes everything.

**Step 1. The role and the vaults.** AWS Backup uses a role with two AWS managed policies;
`backup-trust-policy.json` lets `backup.amazonaws.com` assume it, like lesson 4.4's trust policy:

```bash
export AWS_REGION=eu-west-1
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
ROLE="arn:aws:iam::$ACCOUNT_ID:role/cafe-backup-role"
aws iam create-role --role-name cafe-backup-role \
  --assume-role-policy-document file://backup-trust-policy.json
for p in AWSBackupServiceRolePolicyForBackup AWSBackupServiceRolePolicyForRestores; do
  aws iam attach-role-policy --role-name cafe-backup-role \
    --policy-arn "arn:aws:iam::aws:policy/service-role/$p"; done
aws backup create-backup-vault --backup-vault-name cafe-vault
aws backup create-backup-vault --backup-vault-name cafe-vault-dr --region eu-central-1
```

**Step 2. Something to protect.** A 1 GiB volume, tagged like everything of the café's:

```bash
VOL=$(aws ec2 create-volume --availability-zone eu-west-1a --size 1 --volume-type gp3 \
  --tag-specifications 'ResourceType=volume,Tags=[{Key=Project,Value=cafe}]' \
  --query VolumeId --output text)
aws ec2 wait volume-available --volume-ids "$VOL"
```

**Step 3. Back it up now.** An on-demand backup job, outside any plan:

```bash
JOB=$(aws backup start-backup-job --backup-vault-name cafe-vault \
  --resource-arn "arn:aws:ec2:$AWS_REGION:$ACCOUNT_ID:volume/$VOL" \
  --iam-role-arn "$ROLE" --query BackupJobId --output text)
aws backup describe-backup-job --backup-job-id "$JOB" --query State --output text
```

Run the last line again until it prints `COMPLETED`, a few minutes.

**Step 4. The restore drill.** Restore the recovery point as a new volume in another zone, then
check that it exists:

```bash
RP=$(aws backup list-recovery-points-by-backup-vault --backup-vault-name cafe-vault \
  --query 'RecoveryPoints[0].RecoveryPointArn' --output text)
RJOB=$(aws backup start-restore-job --recovery-point-arn "$RP" --iam-role-arn "$ROLE" \
  --resource-type EBS \
  --metadata '{"availabilityZone":"eu-west-1b","volumeType":"gp3","volumeSize":"1"}' \
  --query RestoreJobId --output text)
aws backup describe-restore-job --restore-job-id "$RJOB" \
  --query '[Status,CreatedResourceArn]' --output text
```

When it shows `COMPLETED` and a volume ARN, time how long it took from the start: that's your
measured recovery time for this resource, the number to compare with the RTO.

**Step 5. The daily plan.** `cafe-daily-plan.json` backs up at 03:00 Dublin time into
`cafe-vault`, keeps recovery points for 35 days and copies each one to Frankfurt:

```json
// cafe-daily-plan.json
{
  "BackupPlanName": "cafe-daily",
  "Rules": [
    {
      "RuleName": "daily",
      "TargetBackupVaultName": "cafe-vault",
      "ScheduleExpression": "cron(0 3 * * ? *)",
      "ScheduleExpressionTimezone": "Europe/Dublin",
      "StartWindowMinutes": 60,
      "Lifecycle": { "DeleteAfterDays": 35 },
      "CopyActions": [
        {
          "DestinationBackupVaultArn": "arn:aws:backup:eu-central-1:ACCOUNT_ID:backup-vault:cafe-vault-dr",
          "Lifecycle": { "DeleteAfterDays": 35 }
        }
      ]
    }
  ]
}
```

`cafe-selection.json` assigns volumes and databases tagged `Project=cafe`, with the role:

```json
// cafe-selection.json
{
  "SelectionName": "project-cafe",
  "IamRoleArn": "arn:aws:iam::ACCOUNT_ID:role/cafe-backup-role",
  "Resources": ["arn:aws:ec2:*:*:volume/*", "arn:aws:rds:*:*:db:*"],
  "ListOfTags": [{ "ConditionType": "STRINGEQUALS", "ConditionKey": "Project", "ConditionValue": "cafe" }]
}
```

```bash
sed "s/ACCOUNT_ID/$ACCOUNT_ID/" cafe-daily-plan.json > plan.json
sed "s/ACCOUNT_ID/$ACCOUNT_ID/" cafe-selection.json > selection.json
PLAN=$(aws backup create-backup-plan --backup-plan file://plan.json \
  --query BackupPlanId --output text)
SEL=$(aws backup create-backup-selection --backup-plan-id "$PLAN" \
  --backup-selection file://selection.json --query SelectionId --output text)
```

The plan runs tonight; this drill doesn't wait for it.

**Step 6. Clean up,** in reverse: the plan, the recovery point, the volumes, the vaults, the role.
The first line takes the restored volume's ID from the end of its ARN:

```bash
NEW=$(aws backup describe-restore-job --restore-job-id "$RJOB" \
  --query CreatedResourceArn --output text); NEW=${NEW##*/}
aws backup delete-backup-selection --backup-plan-id "$PLAN" --selection-id "$SEL"
aws backup delete-backup-plan --backup-plan-id "$PLAN"
aws backup delete-recovery-point --backup-vault-name cafe-vault --recovery-point-arn "$RP"
aws ec2 delete-volume --volume-id "$VOL"
aws ec2 delete-volume --volume-id "$NEW"
aws backup delete-backup-vault --backup-vault-name cafe-vault
aws backup delete-backup-vault --backup-vault-name cafe-vault-dr --region eu-central-1
for p in AWSBackupServiceRolePolicyForBackup AWSBackupServiceRolePolicyForRestores; do
  aws iam detach-role-policy --role-name cafe-backup-role \
    --policy-arn "arn:aws:iam::aws:policy/service-role/$p"; done
aws iam delete-role --role-name cafe-backup-role
```

A vault can only be deleted once it's empty; if the plan ran overnight, delete those recovery
points in both Regions first.

## Common mistakes

- **Never testing a restore.** A backup you haven't restored is a hope; measure the time against
  the RTO.
- **Backups in the same place as the data.** Copy to another Region, and ideally another account.
- **Relying on Multi-AZ as a backup.** The standby copies deletes and corruption too.
- **Retention shorter than discovery.** If problems are noticed after a week, keep more than a week.

## Recap

- RPO is how much data the café can lose; RTO is how long it can be down. The business sets both.
- AWS Backup protects many services from one place with vaults, plans, rules and selections.
- Rules set frequency, retention and copies to another Region; Vault Lock stops early deletion.
- A restore drill proves the backup works and measures the real recovery time.

**You now know how to back up the café and prove you can restore it.** Next, lesson 23.3 plans for
the worst case: disaster recovery strategies.
