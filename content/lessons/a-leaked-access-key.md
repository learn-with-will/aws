---
slug: a-leaked-access-key
title: "A leaked access key"
topic: secrets-and-configuration
kind: troubleshoot
summary: "An access key reached a public GitHub repository. What AWS does, what you do first, how to check for misuse, and how to stop needing keys at all."
goal: "Respond to a leaked access key in order: deactivate it, check its use in CloudTrail, delete it, follow the support case, and replace keys with roles."
requires: [secrets-manager-and-parameter-store, roles-for-ec2]
api: ["aws iam update-access-key", "aws cloudtrail lookup-events", "aws iam delete-access-key"]
aliases: []
tags: [security, access-keys, incident-response, cloudtrail, github]
related: [roles-for-ec2, secrets-manager-and-parameter-store, aws-cli, aws-cloudtrail]
---
## What you see

> **Key idea:** a key that reached a public repository must be treated as **known to attackers**, within minutes.

Before the café had roles, a developer created an IAM user `cafe-scripts` with an access key, so a
script on their laptop could upload menu photos. The key sat in a `.env` file:

```text
AWS_ACCESS_KEY_ID=AKIA…
AWS_SECRET_ACCESS_KEY=…
```

`git add .` took the file along, and the commit went to a public GitHub repository. Minutes later:

- An email arrives from AWS, a notification appears in the **AWS Health Dashboard**, and AWS opens
  a **support case** about an exposed access key.
- The user `cafe-scripts` suddenly has a new policy attached: **`AWSCompromisedKeyQuarantineV3`**.
- The developer's script still works.

## Why it happens

> **Key idea:** long-term keys **live in files**, and files get **committed**.

An access key never expires on its own. It works from anywhere on the internet, for whoever has
it, until someone deactivates it. Bots scan public repositories for keys continuously, so a pushed
key can be tried within minutes.

GitHub's **secret scanning** recognizes AWS keys in public repositories and reports them to AWS, a
secret scanning partner. AWS then reacts on its own:

- It attaches the AWS managed policy `AWSCompromisedKeyQuarantineV3` to the user. The policy
  **denies** certain actions, to limit the damage from fraud such as unexpected charges without
  touching your existing resources. Its description says: don't remove it; follow the instructions
  in the support case instead.
- It tells you through email, the Health Dashboard and a support case.

> **You might think:** "AWS quarantined the key, so it's handled."
>
> **Actually:** the quarantine policy only blocks some actions. The key still works for everything
> else the user may do. Only you can deactivate and delete it.

## How to fix it

> **Key idea:** **deactivate** first, then **investigate**, then **delete** and **replace** with something that has no key.

You need the AWS CLI signed in as your administrative user.

**Step 1. Deactivate the key.** It stops working at once, and it can be reactivated if something
critical breaks:

```bash
KEY=AKIAIOSFODNN7EXAMPLE
aws iam update-access-key --user-name cafe-scripts \
  --access-key-id "$KEY" --status Inactive
aws iam get-access-key-last-used --access-key-id "$KEY"
```

The second command shows when, in which Region and with which service the key was last used. If
that's not your script, someone else has used it.

**Step 2. Find what the key did.** CloudTrail's **event history** keeps the last 90 days of
management events in each Region, searchable by access key. Check every Region you can use, because
attackers often launch servers in Regions you never look at:

```bash
for r in $(aws account list-regions \
    --region-opt-status-contains ENABLED ENABLED_BY_DEFAULT \
    --query 'Regions[].RegionName' --output text); do
  echo "== $r"
  aws cloudtrail lookup-events --region "$r" \
    --lookup-attributes AttributeKey=AccessKeyId,AttributeValue="$KEY" \
    --query 'Events[].[EventTime,EventName]' --output text
done
```

Look for anything the script never does: `RunInstances`, `CreateUser`, `CreateAccessKey`,
`CreateLoginProfile`, `PutBucketPolicy`. IAM events appear in `us-east-1`.

**Step 3. Undo what you didn't do.** Terminate instances you didn't launch, delete users, keys and
roles you didn't create, and check the bill in Cost Explorer (lesson 5.2). Reply to the support
case if you find misuse; AWS can help.

**Step 4. Delete the key, then the user.** The script will use something better (step 5), so the
user `cafe-scripts` has no job left:

```bash
aws iam delete-access-key --user-name cafe-scripts --access-key-id "$KEY"
aws iam list-access-keys --user-name cafe-scripts
```

The list is empty. Leave `AWSCompromisedKeyQuarantineV3` attached and follow the support case's
instructions; when the case is closed, delete the whole user in the IAM console (**Users**, select
it, **Delete**), which removes its policies too.

**Step 5. Remove the need for a key.**

- **On AWS**, code uses a role: an instance profile on EC2 (lesson 12.2), an execution role in
  Lambda (lesson 8.2).
- **On a laptop**, the developer runs `aws login` (lesson 2.5) with their own user. The AWS CLI and
  the AWS SDK for JavaScript both use those short-lived credentials, so the script needs no key.
- **From GitHub Actions**, deployments assume a role through OpenID Connect (lesson 19.1).

**Step 6. Clean up the repository and prevent the next one.**

- Remove the file and add `.env` to `.gitignore`. Rewriting Git history doesn't reach other
  people's clones; the key is dead, which is what matters.
- On GitHub, keep **secret scanning** on and turn on **push protection**, which blocks a push that
  contains a recognized secret before it lands.
- Review IAM for any other user with an access key: the IAM console's **Users** page shows the age
  of each user's oldest active key.

## Recap

- A leaked access key is usable by anyone until you deactivate it; bots find public keys fast.
- AWS reacts with an email, a Health notification, a support case and the
  `AWSCompromisedKeyQuarantineV3` policy, which blocks only some actions.
- Deactivate first, check `get-access-key-last-used` and CloudTrail event history in every Region,
  undo what you didn't do, then delete the key and follow the support case before removing the user.
- Replace keys with roles on AWS, `aws login` on laptops, and OpenID Connect for deployments.
- Ignore `.env` files and turn on secret scanning with push protection.

**You now know what to do when a key escapes, and how to stop having keys.** Next, lesson 13.3
builds the café's whole ordering app on AWS, with no keys or passwords anywhere in it.
