---
slug: amazon-web-services
title: "Amazon Web Services"
topic: aws
kind: concept
summary: "What AWS is: cloud services run from Regions around the world, grouped by job, all reached through the same APIs, and the six advantages AWS names."
goal: "Describe what AWS offers, name the service groups the café will use, explain AWS's six advantages of cloud computing, and see why everything is an API call."
requires: [cloud-computing, cloud-service-models, cloud-deployment-models]
aliases: []
tags: [aws, cloud, services, api, fundamentals]
related: [aws-accounts, aws-management-console, aws-cli, regions]
---
## Why you need it

> **Key idea:** **AWS** is a public cloud: many separate services you rent and combine, each paid for as you use it.

Chapter 1 settled the café's question in general terms: rent computing over the internet instead of
running a server in the back office. Now it has to pick a provider, and this course picks **Amazon
Web Services (AWS)**.

Before creating an account, it helps to know what you're signing up for. AWS isn't one product you
install. It's a catalogue of services that each do one job, and the café will use a handful of them.
This lesson gives you the map: what AWS is, how its services are grouped, why AWS says businesses
use it, and the one idea that makes every later lesson easier: everything you do in AWS is a call to
an API.

## What AWS is

> **Key idea:** AWS rents out IT **building blocks** on demand, from data centers in many **Regions**.

AWS's own overview whitepaper puts it this way: in 2006, AWS began offering IT infrastructure to
businesses as **web services**, which is what we now call cloud computing. It offers compute,
storage, databases, networking, analytics, developer tools, security and more, available in seconds
with pay-as-you-go pricing.

Those services run in AWS's data centers, grouped into **Regions** around the world. You choose a
Region for most things you create, so the café's data stays close to its customers. Chapter 3
explains Regions, Availability Zones and the edge locations that bring content closer to users.

A **service** is a product with its own name, console page and API, such as **Amazon EC2** (virtual
servers) or **Amazon S3** (file storage). Names start with "Amazon" or "AWS"; the prefix doesn't
mean anything for how you use the service.

## Service groups

> **Key idea:** services are grouped by **job**; learn the groups first, then the few services in each that you need.

The overview whitepaper sorts AWS's services into categories. These are the ones the café meets in
this course:

| Group | The café uses |
|---|---|
| Compute | Amazon EC2, AWS Lambda |
| Containers | Amazon ECS, Amazon ECR |
| Storage | Amazon S3 |
| Databases | Amazon RDS, Amazon DynamoDB |
| Networking and content delivery | Amazon VPC, Amazon CloudFront, Amazon Route 53 |
| Security, identity, and compliance | AWS IAM, AWS Secrets Manager |
| Management and governance | Amazon CloudWatch, AWS CloudTrail |
| Cloud Financial Management | AWS Budgets, AWS Cost Explorer |

Other groups matter to other businesses. You should recognize them, even though the café doesn't
use them (the Cloud Practitioner exam asks about them too):

- **AI and machine learning:** Amazon SageMaker AI builds and trains your own models; Amazon Lex
  builds chatbots; Amazon Bedrock offers ready-made foundation models.
- **Analytics:** Amazon Athena queries files in S3 with SQL; Amazon Kinesis handles streams of
  data; AWS Glue prepares and catalogs data; Quick Sight, formerly Amazon QuickSight, builds
  dashboards.
- **Business applications:** Amazon Connect runs a contact center; Amazon SES sends e-mail.
- **End-user computing:** Amazon WorkSpaces and Amazon AppStream 2.0 stream desktops and apps to
  people's own computers; WorkSpaces Secure Browser streams a web browser.
- **Frontend and mobile:** AWS Amplify builds and hosts web and mobile apps.
- **Internet of Things:** AWS IoT Core connects devices such as sensors.
- **Developer tools:** AWS CodeBuild and AWS CodePipeline build and deploy code (lesson 19.1).

There are many more groups, from media to satellite services, and AWS keeps adding services.
Nobody uses all of them. A small business like the café needs a server or a function to
run its code, somewhere to store files and data, a network, access control, monitoring and a way
to watch the bill. That's the path this course follows.

> **You might think:** "I have to learn the whole catalogue before I can build anything."
>
> **Actually:** AWS describes itself as many services "that you can use in combinations tailored to
> your business". You learn the services your app needs, when it needs them.

## Six advantages of cloud computing

> **Key idea:** AWS names **six** reasons to use the cloud; each one answers a problem the café has today.

AWS's overview whitepaper lists six advantages. In plain words, with the café's version of each:

1. **Trade fixed expense for variable expense.** Pay only for what you use, instead of buying
   servers before you know how much you'll need. The café stops buying hardware up front.
2. **Benefit from massive economies of scale.** Usage from a huge number of customers is pooled, so
   AWS can offer lower pay-as-you-go prices than the café could get running its own machines.
3. **Stop guessing capacity.** Use as much or as little as you need, and scale up and down with a
   few minutes' notice. The lunch rush gets more capacity; the quiet afternoon gets less.
4. **Increase speed and agility.** New resources are a click away, in minutes instead of weeks. A
   new idea, such as online ordering, can be tried quickly and cheaply.
5. **Stop spending money running and maintaining data centers.** Spend time on the café's customers,
   not on racking, cabling and powering servers.
6. **Go global in minutes.** Deploy in more Regions with a few clicks, closer to customers. That's
   less urgent for one café, but the second shop could be in another country.

None of these makes the cloud automatically cheaper. Lesson 1.1 explained why: you pay for what you
leave running, and chapter 5 sets up a budget before anything costs money.

## Everything is an API call

> **Key idea:** the console, the CLI and the SDKs are different **front doors** to the same **APIs**.

An **API** (application programming interface) is a set of operations a program can call, such as
"start a server" or "list my files". Every AWS service has one, and every way of using AWS goes
through it:

- The **AWS Management Console** is a website: you click, and it calls the API for you (lesson 2.4).
- The **AWS CLI** is a command-line tool that gives direct access to the same public APIs
  (lesson 2.5). AWS's CLI guide states that all infrastructure administration functions in the
  console are also available in the API and CLI.
- The **AWS SDKs** are libraries for programming languages; the café's Node.js code uses the SDK
  for JavaScript from chapter 12 on.

```flow
you: You | the café's admin @neutral
console: Console | clicks @blue
cli: AWS CLI | commands @blue
sdk: SDK | the café's code @blue
api: AWS APIs | one per service @primary
you -> console
you -> cli
you -> sdk
console -> api
cli -> api
sdk -> api
```

This has three practical results. Anything you click can also be scripted and repeated, which is
why this course shows commands. Every request is checked by the same permission system, whichever
door it came through (chapter 4). And every request can be recorded: AWS CloudTrail logs actions
taken in the console, the CLI and the SDKs alike (lesson 17.5).

## Common mistakes

- **Treating AWS as one product.** It's many services with separate settings, permissions and
  prices.
- **Trying to learn every service.** Start from what your app needs.
- **Assuming the console is the "real" AWS.** It's one client of the APIs; the CLI and SDKs do the
  same things.
- **Expecting the six advantages to happen by themselves.** Pay-as-you-go only saves money if you
  turn off what you don't use.

## Recap

- AWS has offered IT infrastructure as web services since 2006, from data centers in Regions around
  the world.
- Services are grouped by job: compute, storage, databases, networking, security, management and
  more.
- AWS's six advantages: variable instead of fixed expense, economies of scale, no capacity guessing,
  speed and agility, no data centers to run, and going global in minutes.
- The console, the CLI and the SDKs all call the same APIs, so everything can be scripted and is
  checked and recorded the same way.

**You now know what AWS is and how its pieces fit together.** Next, lesson 2.2 creates the café's
own AWS account and locks down its most powerful user.
