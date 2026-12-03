---
slug: shared-responsibility-model
title: "Shared responsibility model"
topic: identity-and-access
kind: concept
summary: "Who keeps what safe: AWS secures the cloud itself, you secure what you put in it, and the line moves with each service you choose."
goal: "Explain security of the cloud and security in the cloud, place the line for EC2, RDS, Lambda and S3, name shared controls, and find AWS's audit reports."
requires: [cloud-service-models, amazon-web-services]
aliases: [shared-responsibility-by-service, shared-controls-and-compliance]
tags: [security, shared-responsibility, compliance, artifact]
related: [cloud-service-models, iam-users-and-groups, iam-policies, defense-in-depth]
---
## Why you need it

> **Key idea:** moving to AWS **hands over** part of the security work, **not all of it**.

When the café's server sat in the back office, the café owned every part of its security: the locked
door, the power, the operating system, the passwords and the data. Once the ordering app runs on
AWS, nobody at the café can walk into the data center, so some of that work has clearly moved to AWS.
But which part?

AWS answers with the **shared responsibility model**. Getting it wrong works both ways: you either
worry about things AWS already does, or, much worse, you assume AWS protects something it doesn't.

## Security of the cloud, security in the cloud

> **Key idea:** AWS is responsible for security **of** the cloud; you are responsible for security **in** the cloud.

AWS's own wording draws the line in two short phrases:

- **Security *of* the cloud** is AWS's job. AWS protects the infrastructure that runs its
  services: the hardware, the software, the networking and the facilities. That includes the
  physical security of the data centers and everything from the host operating system and
  virtualization layer downwards.
- **Security *in* the cloud** is your job. What exactly that means depends on the services you
  choose, and you're also responsible for things only you know: how sensitive your data is, your
  own business's requirements, and the laws that apply to you.

A simple test: if it's something you **create, configure or put** into AWS (an instance, a
firewall rule, a user, a file), keeping it safe is your part.

> **You might think:** "AWS is responsible for securing my data."
>
> **Actually:** AWS's model puts *managing your data* on your side, including its encryption
> options, classifying it and setting permissions with IAM. AWS gives you the tools; whether a
> bucket is public or a password is strong is up to you.

## How the line moves

> **Key idea:** the more AWS **manages** for you, the **less** is left on your side.

Lesson 1.2 described IaaS, PaaS and SaaS as "who looks after what". The same idea decides where
the line falls for each AWS service the café will use:

| Service | What the café still looks after |
|---|---|
| EC2 (6.2) | Guest OS updates, the app, security groups, data, access |
| RDS (10.2) | Database settings, network access, data, access |
| Lambda (8.2) | Function code and its libraries, data, access |
| S3 (9.2) | Data, encryption options, permissions |

- **Amazon EC2** is IaaS, and AWS's model says it requires you to do *all* the necessary security
  configuration and management: the **guest operating system** (the one running inside your
  instance), including its updates and security patches, the software you install, and the
  security group around each instance. The user data script in lesson 6.2 installed Node.js; keeping
  it patched is now the café's job.
- **Amazon RDS** runs the database for you. The RDS docs list operating system updates and
  database engine patches as maintenance that RDS applies, in a maintenance window you choose. You
  still decide who can reach the database and what's in it.
- **AWS Lambda** runs your code without a server to manage. By default, Lambda applies security
  updates to its managed runtimes automatically. The code itself, and every library it uses, stay
  yours.
- **Amazon S3** is what AWS calls an *abstracted* service: AWS runs the infrastructure, the
  operating system and the platform, and you store and retrieve data through its endpoints. The S3
  docs list your part as managing your data and its encryption, classifying it, and managing access.

Some things never move to AWS, whichever service you choose: **your data**, **your users and
permissions** (the rest of this chapter) and **your configuration choices**.

## Shared controls

> **Key idea:** some controls are **inherited**, some are **shared**, and some are **yours alone**.

Security teams and auditors talk about **controls**: rules and practices that keep a system safe,
such as "patch every server" or "train staff". AWS sorts them into three kinds:

- **Inherited controls** you take over fully from AWS. The example AWS gives is **physical and
  environmental controls**: the café no longer needs a locked server room.
- **Shared controls** apply on both sides, each in its own layer. AWS names three:
  - **Patch management**: AWS patches its infrastructure; you patch your guest operating systems
    and your applications.
  - **Configuration management**: AWS configures its infrastructure devices; you configure your
    own operating systems, databases and applications.
  - **Awareness and training**: AWS trains its employees; you train yours.
- **Customer-specific controls** are yours alone, because they depend on what you build, such as
  keeping certain data inside particular parts of your network.

## Compliance reports

> **Key idea:** **AWS Artifact** gives you AWS's audit reports; your **own** compliance is still yours.

Customers sometimes need to show an auditor that their systems are safe: a card payment provider
may ask for it, for example. AWS can't prove the café is compliant, but it can prove its own side.
**AWS Artifact**, a page in the console, provides on-demand downloads of AWS's security and
compliance documents, such as ISO certifications, PCI reports and SOC reports, all written by
independent auditors.

These reports cover the **inherited** part of the controls. AWS Artifact's own documentation
reminds you that customers are responsible for the documents that show *their* company's
security and compliance.

## Common mistakes

- **"It's in the cloud, so it's secure."** Only AWS's half is done for you.
- **Forgetting the guest operating system on EC2.** It needs updates, like any server.
- **Assuming a managed service manages access.** RDS, Lambda and S3 still need your permissions
  and network rules.
- **Treating AWS's compliance reports as your own.** They cover AWS's controls, not your
  configuration.

## Recap

- AWS secures the cloud: hardware, software, networking and facilities.
- You secure what's in the cloud, and the amount depends on the service: most for EC2, less for RDS
  and Lambda, least for abstracted services like S3.
- Your data, your users and permissions, and your configuration are always yours.
- Controls are inherited (physical security), shared (patching, configuration, training) or yours
  alone.
- AWS Artifact provides AWS's audit reports; your own compliance is still your job.

**You now know which half of the security work is yours.** Next, lesson 4.2 starts on that half:
IAM users and groups for the café's people.
