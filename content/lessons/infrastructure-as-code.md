---
slug: infrastructure-as-code
title: "Infrastructure as code"
topic: infrastructure-as-code
kind: concept
summary: "The café described in files instead of commands: declarative templates, repeatable environments, drift, and CloudFormation, the CDK, SAM and Terraform compared."
goal: "Explain infrastructure as code, declarative vs. imperative, idempotent deployments and drift, and choose between CloudFormation, CDK, SAM and Terraform."
requires: [project-ordering-app]
aliases: [iac-principles-and-benefits, comparing-iac-tools]
tags: [infrastructure-as-code, iac, cloudformation, cdk, sam, terraform]
related: [cloudformation-templates, aws-cdk, deployment-workflows, project-cafe-in-production]
---
## Why you need it

> **Key idea:** commands **build** infrastructure once; **files** describe it so you can build it **again**, the same way.

The project in lesson 13.3 built the café's ordering app with dozens of commands, typed in
order, in one terminal, because the clean-up needed the variables. Now the owner wants a second
copy for testing new features, and later one in another Region. Will the second copy match the
first? Did someone change a security group in the console last week? Nobody knows.

**Infrastructure as code** (IaC) means describing the infrastructure in **files**, keeping them in
Git next to the app's code, and letting a tool create and update the resources from them.

## Declarative, not imperative

> **Key idea:** a **declarative** file says **what should exist**; the tool works out **what to do**.

The scripts in Track 2 were **imperative**: step-by-step instructions. "Create a security group,
then add this rule, then launch an instance." Run the script twice and you get errors, or two of
everything.

An IaC template is **declarative**: it lists the resources and their settings, and the tool
compares that with what exists:

- Nothing exists yet: it creates everything, in an order that respects dependencies.
- The file changed: it changes, adds or removes only what's different.
- Nothing changed: it does nothing.

That last property is **idempotence**: deploying the same file again leaves the same result.
It's what makes a deployment safe to repeat.

## What you gain

> **Key idea:** infrastructure gets the same **review**, **history** and **repeatability** as code.

- **Repeatable environments.** The test copy and the production copy come from the same file, with
  a few **parameters** for the differences, such as the instance size.
- **Review.** A change to a security group is a pull request that someone reads before it's
  deployed (lesson 19.2).
- **History.** Git shows who changed what and why, and reverting a commit reverts the
  infrastructure.
- **Clean deletion.** Deleting a stack deletes everything the file created, in the right order.
  Compare the careful clean-up steps at the end of every Track 2 lesson.

## Drift

> **Key idea:** **drift** is any difference between the file and reality, usually from a change made **by hand**.

Someone opens port 22 in the console to debug at 23:00 and forgets to close it. The file still says
port 80 only; the real security group says otherwise. That gap is **drift**. CloudFormation can
**detect drift** and list the changed properties (lesson 18.3). The rule that prevents it: once a
resource is managed by IaC, change it only through the file.

> **You might think:** "With infrastructure as code, the console is off-limits."
>
> **Actually:** the console is still the best place to **look**: graphs, logs, what a setting
> means. What changes is how you **change** things: in the file, then deploy.

## The tools

> **Key idea:** **CloudFormation** is AWS's engine; the **CDK** and **SAM** write CloudFormation for you; **Terraform** is a separate engine.

| Tool | You write |
|---|---|
| CloudFormation | YAML or JSON templates |
| AWS SAM | Shorter YAML for serverless apps |
| AWS CDK | TypeScript, Python and other languages |
| Terraform | Its own language, HCL |

The first three all end up as a CloudFormation stack; Terraform calls AWS's APIs itself.

- **AWS CloudFormation** is an AWS service. You give it a **template**; it creates the resources
  as one unit called a **stack**, and rolls back if something fails. There's no extra charge for
  AWS resource types; you pay for the resources.
- **AWS SAM** (Serverless Application Model) is an extension of CloudFormation templates with short
  forms for functions, APIs and tables, plus a CLI that builds, tests locally and deploys.
- **AWS CDK** (Cloud Development Kit) lets you write the infrastructure in a programming language,
  with loops, functions and libraries. It **synthesizes** a CloudFormation template and deploys
  that (lesson 18.4).
- **HashiCorp Terraform** has its own language and engine and works with many cloud providers, which
  suits companies that use several. It keeps a **state file** of what it manages; AWS's guidance
  warns that state can hold secrets, so store it encrypted, remotely and with versioning.

For the café, on AWS only, CloudFormation is the foundation: lessons 18.2–18.3 write and deploy a
template by hand, so you can read what the CDK generates in lesson 18.4. The production project in
lessons 24.3–24.4 describe the whole app as one stack, built from nested templates.

## Common mistakes

- **Fixing things by hand "just this once".** The next deployment may undo the fix, or fail; change
  the file.
- **One huge file for everything.** Split by how often things change: network, data, app.
- **Secrets in templates.** Reference Secrets Manager or let the service generate them (lesson
  13.1).
- **Writing IaC after the fact for everything at once.** Start with the next new piece, then bring
  older pieces in.

## Recap

- Infrastructure as code describes resources in files kept in Git and deployed by a tool.
- Declarative templates say what should exist; deploying is idempotent.
- You gain repeatable environments, review, history and clean deletion.
- Drift is a difference between file and reality, usually from manual changes.
- CloudFormation is AWS's engine; SAM and the CDK produce CloudFormation; Terraform has its own.

**You now know why the café describes its infrastructure in files.** Next, lesson 18.2 writes the
first one: a CloudFormation template.
