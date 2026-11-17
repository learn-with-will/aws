---
slug: cloudformation-stacks-and-changesets
title: "CloudFormation Stacks and Change Sets"
topic: observability-and-iac
kind: technique
summary: "Deploy infrastructure stacks, preview modifications using Change Sets, and automate rollbacks."
tags: ['stacks', 'change-sets', 'rollbacks', 'deployments']
related: ['cloudformation-templates', 'iac-principles-and-benefits', 'comparing-iac-tools']
---

> **In one line:** CloudFormation manages resources as single units called Stacks, previewing updates with Change Sets.

## The idea
When CloudFormation processes a template, it instantiates the resources as a single unified operational unit called a **Stack**:

- **Stack Lifecycle:** All resources declared in a template are created, updated, or deleted together as a single stack. Deleting a stack cleanly terminates and deletes every resource managed by that stack in reverse dependency order.
- **Automated Rollback on Failure:** If a single resource fails to create during stack creation (e.g. due to an invalid parameter or quota limit), CloudFormation automatically rolls back all previously created resources to clean up the environment, ensuring you never leave half-configured orphaned resources behind.
- **Change Sets (Safety Preview):** Before applying modifications to an active production stack, you generate a **Change Set**. A change set allows you to preview the exact proposed changes before execution.
- Crucially, change sets identify whether a resource will be updated in place or subject to **Replacement** (where the existing resource is deleted and a new one created, causing downtime or data loss for databases).

## See it
```bash
# Create a new production CloudFormation stack
aws cloudformation create-stack \
  --stack-name "ProductionStorageStack" \
  --template-body file://template.yaml \
  --parameters ParameterKey=BucketPrefix,ParameterValue=prod-data

# Create a Change Set to preview proposed template modifications
aws cloudformation create-change-set \
  --stack-name "ProductionStorageStack" \
  --change-set-name "AddLifecycleRuleChangeSet" \
  --template-body file://template-updated.yaml

# Inspect the change set to verify no resources are accidentally replaced
aws cloudformation describe-change-set \
  --stack-name "ProductionStorageStack" \
  --change-set-name "AddLifecycleRuleChangeSet"
```

> **Tip:** Always generate and inspect a CloudFormation Change Set before updating production stacks to verify whether stateful resources like databases will be replaced.

## Go deeper
**StackSets** extend stack management across multiple AWS accounts and multiple Regions with a single operation. Administrators can automatically deploy centralized baseline IAM roles, CloudWatch alarms, and VPC configurations to all current and future accounts across an entire AWS Organization.

Modern Infrastructure as Code pipelines enforce Automated Policy as Code using tools like AWS CloudFormation Guard and Open Policy Agent (OPA). By scanning templates during continuous integration builds before deployment, security teams automatically prevent insecure configurations—such as unencrypted EBS volumes or public S3 buckets—from ever reaching cloud environments.

Additionally, establishing automated alerting via CloudWatch Alarms and AWS Health events provides early visibility into infrastructure anomalies before they impact end-user service availability.

## Watch out
- Applying stack updates without reviewing Change Sets; changing certain properties (like DB instance identifiers or subnet CIDRs) triggers resource replacement and recreation.
- Stack deletion will fail if an S3 bucket managed by the stack contains objects; the bucket must be empty before stack deletion can complete.

## Remember
- A CloudFormation Stack manages all declared resources as a single unified operational unit.
- Failed deployments trigger automatic rollbacks to restore previous known-good states.
- Always preview modifications using Change Sets to avoid accidental resource replacement.
