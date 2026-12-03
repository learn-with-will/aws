---
slug: defense-in-depth
title: "Defense in depth"
topic: security
kind: concept
summary: "Security in layers, from the edge to the data: what the café already has at each layer, what one break-in can still reach, and zero trust in brief."
goal: "Explain defense in depth, map the café's controls to layers from edge to data, trace what limits an attacker on one instance, and describe zero trust."
requires: [project-ordering-app, security-groups-and-network-acls, least-privilege]
aliases: [defense-in-depth-on-aws]
tags: [security, defense-in-depth, zero-trust, well-architected]
related: [encryption-and-aws-kms, threat-detection-and-protection, shared-responsibility-model, least-privilege]
---
## Why you need it

> **Key idea:** every control **fails** sometimes; **layers** make sure one failure isn't the end.

A medieval castle didn't rely on one wall. It had a moat, an outer wall, an inner wall, a gate with
guards, and a keep where the valuables were. An attacker who crossed the moat still faced the
walls. Security on AWS works the same way, and AWS's Well-Architected Framework names it as a design
principle: **apply security at all layers**, with a defense-in-depth approach of multiple controls,
from the edge of the network through the VPC, load balancing, every instance and compute service,
the operating system, the application and the code.

The café has built most of these layers already, one lesson at a time. This lesson puts them
together and asks the useful question: if one layer fails, what stops the attacker next?

## The café's layers

> **Key idea:** **edge**, **network**, **compute**, **application** and **data**, with **identity** and **detection** across all of them.

```flow
edge: Edge | CloudFront, AWS WAF, Shield @neutral
net: Network | subnets, security groups @blue
comp: Compute | patched OS, IMDSv2 @primary
app: Application | role, secrets @amber
data: Data | encryption, backups @green
edge -> net
net -> comp
comp -> app
app -> data
```

| Layer | The café's controls | Lessons |
|---|---|---|
| Edge | CloudFront over HTTPS; AWS WAF and Shield | 20.2, 21.3 |
| Network | Private subnets; the security-group chain | 11.1–11.3 |
| Compute | Amazon Linux 2023 updates; IMDSv2; no SSH | 6.2, 12.2 |
| Application | A least-privilege role; secrets out of code | 12.1, 13.1 |
| Data | Encryption; backups; versioning, Object Lock | 9.4, 10.3, 21.2 |

Two more run across every layer:

- **Identity**: one user per person with MFA (lesson 4.2), roles instead of access keys (lesson
  4.4), and GitHub deployments through OIDC (lesson 19.1).
- **Detection**: CloudTrail records every API call (lesson 17.5), alarms watch for errors (lesson
  17.3), and GuardDuty looks for threats (lesson 21.3). A layer you can't see failing protects less.

## One break-in, traced

> **Key idea:** the question isn't only "can they get in?" but "**what can they reach** once they're in?"

Suppose a bug in a library lets an attacker run commands on one API instance. Follow them through
the café's layers:

1. **The instance itself.** It sits in a private subnet with no public address, so the attacker
   can't open a direct connection to it, only work through the hole they found.
2. **Its credentials.** The instance has `cafe-api-role`. Its policy allows reading menu photos,
   reading one secret and connecting to Systems Manager. It can't create users, launch instances or
   delete buckets: the attacker inherits a small set of permissions, not the account.
3. **The network.** `cafe-db-sg` accepts the database port only from `cafe-api-sg`. The attacker can
   reach the database, as the API can, but nothing else inside the VPC.
4. **The data.** Database backups and receipts with Object Lock can't be deleted from here.
   Encryption keys are in AWS KMS, not on the instance.
5. **Detection.** GuardDuty can spot the instance talking to a known malicious address, and
   CloudTrail shows every AWS call the role made.

Each layer didn't prevent the break-in, but each one made it **smaller**. That reduced reach is
often called the **blast radius**.

> **You might think:** "The instances are in private subnets, so they're safe."
>
> **Actually:** a private subnet only stops connections from the internet. An attacker who gets in
> through the application is already inside. That's why the role, the security groups and the data
> controls matter as much as the network.

## Layers that check each other

> **Key idea:** inner layers shouldn't **trust** outer ones; each layer checks for itself.

A layer that trusts the one before it adds less than it seems. Three examples from the café:

- **The database requires TLS and a password**, even though only the API's security group may
  connect. If a security group rule is ever widened by mistake, the password and TLS still stand.
- **The API validates every order**, even though AWS WAF filters common attacks in front of it.
  WAF's managed rules don't know the café's business rules.
- **The photos bucket allows only CloudFront** (lesson 20.2), even though Block Public Access is on.
  Either one alone would keep the bucket private; together, one mistake isn't enough.

## Zero trust

> **Key idea:** **zero trust** grants access by **who** is asking and whether they're allowed, not by **where** the request comes from.

Traditional networks trusted anything inside the office or the VPN. AWS describes **zero trust** as
a security model in which access to data shouldn't be decided only by **network location**: users
and systems must strongly prove their identity, and fine-grained, identity-based authorization is
checked before every access.

The café already follows the idea in its AWS calls. Every request to AWS is signed and authorized
by IAM, whether it comes from inside the VPC or not, and the database checks a password and TLS
from callers inside its own network. For people reaching internal apps, **AWS Verified Access**
checks each request against identity and device requirements, without a VPN.

Zero trust doesn't replace the network layers; it adds identity checks to them.

## Common mistakes

- **Relying on one strong layer.** A perfect firewall doesn't help once the application is
  compromised.
- **Broad roles on the instances.** The role is what an attacker inherits; keep it small.
- **Layers that trust each other.** Each layer should check for itself.
- **No detection.** Without CloudTrail and alerts, a quiet break-in goes unnoticed.

## Recap

- Defense in depth uses several independent controls, so one failure isn't enough.
- The café's layers run from the edge through network, compute and application to the data, with
  identity and detection across them.
- Asking "what can they reach once inside?" shows the value of small roles and narrow security
  groups.
- Inner layers check for themselves instead of trusting outer ones.
- Zero trust decides access by verified identity, not network location.

**You now know how the café's layers work together.** Next, lesson 21.2 looks at the innermost one:
encryption with AWS KMS.
