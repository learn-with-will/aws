---
slug: roles-for-ec2
title: "Roles for EC2"
topic: access-for-applications
kind: task
summary: "The café API reads menu photos from S3 with no keys anywhere: an instance profile, credentials from IMDSv2, the AWS SDK for JavaScript, and Session Manager."
goal: "Attach a role to an EC2 instance through an instance profile, explain how IMDSv2 and the SDK find its credentials, and read an S3 object from code with no keys."
requires: [iam-roles, ec2-instances, least-privilege]
api: ["aws iam create-instance-profile", "aws iam add-role-to-instance-profile", "aws ssm start-session"]
aliases: [ec2-instance-profiles-and-metadata, aws-sdks-and-programmatic-access]
tags: [iam, ec2, instance-profile, imds, sdk, session-manager]
related: [iam-roles, ec2-instances, secrets-manager-and-parameter-store, access-denied]
---
## Why you need it

> **Key idea:** code on EC2 gets its AWS permissions from a **role**, never from a key in a file.

The café API will show menu photos that live in an S3 bucket. To read them it must send signed
requests to S3, which needs credentials. Lesson 4.4 designed the answer: a role, `cafe-api-role`,
that EC2 may assume and that may read `menu/*` in the photos bucket. This lesson attaches it to an
instance and reads a photo from Node.js, with no access key anywhere.

## Instance profiles

> **Key idea:** an **instance profile** is the container that carries **one role** onto an instance.

EC2 doesn't attach roles directly. It uses an **instance profile**, a container for exactly one
IAM role. When you create a role for EC2 in the IAM console, the console creates an instance profile
with the same name for you. With the CLI, you create both yourself, and you name the *profile* when
launching:

```text
cafe-api-profile  (instance profile)
  └─ cafe-api-role  (trust: ec2.amazonaws.com; permissions: read menu photos)
```

An instance profile holds one role, and the limit can't be raised; a role can be in several
profiles. To change what an instance may do, change the role's policies or replace its profile.

## Credentials from instance metadata

> **Key idea:** the instance asks **IMDSv2** at `169.254.169.254` for the role's **temporary** credentials.

Every instance can reach the **instance metadata service** (IMDS), a link-local address,
`169.254.169.254`, that answers only from inside the instance. Among other things it serves the
role's credentials under `iam/security-credentials/`, followed by the role's name. AWS rotates them automatically and
makes new ones available at least five minutes before the old ones expire.

**IMDSv2** protects that address with a session token: a `PUT` request returns a token, and every
`GET` must carry it. Instances launched from the Amazon Linux 2023 image require IMDSv2 by default
(the older, token-less IMDSv1 is off) and set the **hop limit** to 2, so containers on the instance
can still reach it.

```sequence
@steps
actor a: Node.js API | AWS SDK @neutral
actor m: IMDSv2 | 169.254.169.254 @primary
actor s: S3 | photos bucket @blue
a -> m: PUT token, then GET credentials
m -> a: temporary credentials for cafe-api-role
a -> s: GetObject menu/latte.jpg (signed)
s -> a: the photo
```

## How the SDK finds credentials

> **Key idea:** the SDK tries a **chain** of sources; on EC2 with no other settings, it ends at **instance metadata**.

The AWS SDK for JavaScript v3 looks for credentials in a fixed order and stops at the first it
finds: environment variables (`AWS_ACCESS_KEY_ID` and friends) first, then the shared `config` and
`credentials` files and single sign-on, then container credentials, and instance metadata last. So
the code doesn't mention credentials at all:

```javascript
// photo-test/photo.mjs
import { S3Client, GetObjectCommand } from "@aws-sdk/client-s3";

const s3 = new S3Client({ region: "eu-west-1" });
const photo = await s3.send(new GetObjectCommand({
  Bucket: process.env.PHOTOS,
  Key: "menu/latte.jpg",
}));
const bytes = await photo.Body.transformToByteArray();
console.log(`menu/latte.jpg: ${bytes.length} bytes, ${photo.ContentType}`);
```

> **You might think:** "If I also set an access key in the environment, the role is a fallback."
>
> **Actually:** environment variables come **first** in the chain, so a forgotten key wins over the
> role, with that key's permissions. Leave them unset on EC2.

## Session Manager

> **Key idea:** **Session Manager** opens a shell through Systems Manager: **no SSH key**, **no open port**.

AWS Systems Manager's **Session Manager** gives you a shell on an instance through the SSM Agent,
which is preinstalled on Amazon Linux 2023. It needs three things: the instance's role must allow
it (the AWS managed policy `AmazonSSMManagedInstanceCore`), the instance must reach the Systems
Manager endpoints over HTTPS, and your computer needs the **Session Manager plugin** for the CLI.
Port 22 can stay closed.

## Try it

You need the AWS CLI signed in as your administrative user and the **Session Manager plugin**
(AWS's Session Manager docs link an installer for each system). Put the two policy files from
lesson 4.4 and a small JPEG named `latte.jpg` in one folder, and run the commands there. The
instance costs a little until step 6 deletes it.

**Step 1. A photos bucket.** Bucket names are global, so add a number:

```bash
export AWS_REGION=eu-west-1
PHOTOS="cafe-photos-$RANDOM$RANDOM"
aws s3 mb "s3://$PHOTOS"
aws s3 cp latte.jpg "s3://$PHOTOS/menu/latte.jpg"
sed "s/cafe-photos-7f3a/$PHOTOS/" photos-read-policy.json > photos-policy.json
```

**Step 2. The role,** from lesson 4.4, plus Session Manager:

```bash
aws iam create-role --role-name cafe-api-role \
  --assume-role-policy-document file://trust-policy.json \
  --tags Key=Project,Value=cafe
aws iam put-role-policy --role-name cafe-api-role \
  --policy-name read-menu-photos \
  --policy-document file://photos-policy.json
aws iam attach-role-policy --role-name cafe-api-role \
  --policy-arn arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore
```

**Step 3. The instance profile.**

```bash
aws iam create-instance-profile --instance-profile-name cafe-api-profile
aws iam add-role-to-instance-profile \
  --instance-profile-name cafe-api-profile --role-name cafe-api-role
aws iam wait instance-profile-exists --instance-profile-name cafe-api-profile
sleep 10
```

IAM changes take a few seconds to reach EC2; if step 4 says the profile is invalid, wait and retry.

**Step 4. An instance with the profile,** in the default VPC with its default security group, so
no port is open to the internet:

```bash
ID=$(aws ec2 run-instances \
  --image-id resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 \
  --instance-type t3.micro \
  --iam-instance-profile Name=cafe-api-profile \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=cafe-api},{Key=Project,Value=cafe}]' \
  --query 'Instances[0].InstanceId' --output text)
aws ec2 wait instance-status-ok --instance-ids "$ID"
echo "PHOTOS=$PHOTOS"
```

Note the bucket name it prints.

**Step 5. Inside the instance.** Open a session (it can take a minute after launch before the agent
registers):

```bash
aws ssm start-session --target "$ID"
```

In the session, see the token and the role's credentials, then which identity AWS sees:

```bash
TOKEN=$(curl -s -X PUT http://169.254.169.254/latest/api/token \
  -H "X-aws-ec2-metadata-token-ttl-seconds: 300")
curl -s -H "X-aws-ec2-metadata-token: $TOKEN" \
  http://169.254.169.254/latest/meta-data/iam/security-credentials/
aws sts get-caller-identity --query Arn --output text
```

The second command prints `cafe-api-role`. The last prints an ARN with
`assumed-role/cafe-api-role/` followed by the instance ID: the AWS CLI, preinstalled on the image,
used the role too. Now the SDK: install Node.js 24 and npm, then create `photo.mjs` from above with
`nano` and run it, with your bucket name from step 4 in place of `cafe-photos-1234567890`:

```bash
sudo dnf install -y nodejs24 nodejs24-npm
mkdir ~/photo-test && cd ~/photo-test
npm-24 install @aws-sdk/client-s3
nano photo.mjs
PHOTOS=cafe-photos-1234567890 node-24 photo.mjs
exit
```

It prints `menu/latte.jpg: … bytes, image/jpeg`. Change the key to `receipts/today.txt` and you get
`AccessDenied`: the role may read `menu/*` in one bucket and nothing else.

**Step 6. Clean up.** The project in lesson 13.3 creates the role again with more permissions:

```bash
aws ec2 terminate-instances --instance-ids "$ID"
aws ec2 wait instance-terminated --instance-ids "$ID"
aws iam remove-role-from-instance-profile \
  --instance-profile-name cafe-api-profile --role-name cafe-api-role
aws iam delete-instance-profile --instance-profile-name cafe-api-profile
aws iam detach-role-policy --role-name cafe-api-role \
  --policy-arn arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore
aws iam delete-role-policy --role-name cafe-api-role --policy-name read-menu-photos
aws iam delete-role --role-name cafe-api-role
aws s3 rb "s3://$PHOTOS" --force
```

## Common mistakes

- **Naming the role instead of the profile at launch.** `--iam-instance-profile` takes the profile;
  with the CLI the names can differ.
- **Access keys in environment variables on the instance.** They come first in the chain and
  override the role.
- **Turning IMDSv1 back on for an old tool.** Update the tool; IMDSv2 protects the credentials.
- **No route to Systems Manager.** An instance in a private subnet needs a NAT gateway or interface
  endpoints (lesson 11.5) before Session Manager can reach it.

## Recap

- An instance profile carries one role onto an instance; with the CLI you create both.
- The role's temporary credentials come from IMDSv2, rotated automatically.
- Amazon Linux 2023 instances require IMDSv2 by default, with a hop limit of 2.
- The SDK's credential chain checks environment variables first and instance metadata last, so code
  on EC2 needs no keys.
- Session Manager gives a shell without SSH keys or open ports, through `AmazonSSMManagedInstanceCore`
  and the plugin.

**You now know how code on EC2 gets AWS permissions without a single stored key.** Next, lesson 12.3
reads the error you get when a permission is missing: Access Denied.
