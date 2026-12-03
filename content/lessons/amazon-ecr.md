---
slug: amazon-ecr
title: "Amazon ECR"
topic: containers
kind: task
summary: "A private home for the café's container image: a repository, signing Docker in, pushing a tagged image, lifecycle rules that tidy up, and scanning for flaws."
goal: "Create an ECR repository, push the café image with an immutable tag, add a lifecycle policy, turn on scan on push and read the scan findings."
requires: [containers-on-aws, aws-cli]
api: ["aws ecr create-repository", "aws ecr get-login-password", "aws ecr put-lifecycle-policy"]
aliases: [containers-on-aws-and-ecr]
tags: [ecr, containers, docker, registry, image-scanning]
related: [containers-on-aws, amazon-ecs-and-fargate, iam-roles, github-actions-and-aws]
---
## Why you need it

> **Key idea:** ECS can only run an image it can **pull**, so the image needs a **registry** AWS can reach.

The café image exists on the developer's laptop. ECS, running in `eu-west-1`, can't reach that
laptop. The image has to live in a **container registry**: a server that stores images and hands
them out on request. Public registries such as Docker Hub work, but the café's code shouldn't be
public, and pulling from inside AWS is simpler with AWS permissions than with a separate password.

**Amazon ECR** (Elastic Container Registry) is AWS's registry. Every account has a private
**registry** in each Region, and in it you create one **repository** per image.

## Registries, repositories and tags

> **Key idea:** an image's full name is **registry / repository : tag**.

The café image's full name in ECR looks like this:

```text
111122223333.dkr.ecr.eu-west-1.amazonaws.com/cafe-api:1.0.0
```

- `111122223333.dkr.ecr.eu-west-1.amazonaws.com` is the **registry**: your account ID and Region.
- `cafe-api` is the **repository**: all versions of one image.
- `1.0.0` is the **tag**: one version. An image can have several tags.

By default a repository is **mutable**: pushing a new image with an existing tag moves the tag to
it. Then `1.0.0` can mean different code on Monday and Tuesday. Setting the repository to
**IMMUTABLE** makes ECR refuse the second push, so a tag always means the same image. The café uses
immutable tags and a new version number for every release.

## Signing Docker in

> **Key idea:** `aws ecr get-login-password` turns your **AWS sign-in** into a Docker password that lasts **12 hours**.

Docker doesn't know about IAM. ECR bridges the two with an **authorization token**:
`aws ecr get-login-password` asks ECR for one, using your AWS credentials, and you pipe it into
`docker login` with the user name `AWS`. The token works for the registry in the Region that issued
it, for 12 hours. After that, run the command again.

Who may push and pull is ordinary IAM: your administrative user may do anything, and lesson 14.3
gives ECS a role that may pull. No Docker password is ever stored.

## Lifecycle policies

> **Key idea:** a **lifecycle policy** deletes old images **for you**, so the repository doesn't grow forever.

Every push adds an image, and ECR charges for the storage. A **lifecycle policy** is a set of rules
that **expire** (delete) images that match. Rules have a priority: lower numbers win when two rules
pick the same image. ECR applies them within 24 hours of an image matching. The café keeps it
simple:

```json
// cafe-api/lifecycle.json
{
  "rules": [
    {
      "rulePriority": 1,
      "description": "Untagged images: delete after 7 days",
      "selection": { "tagStatus": "untagged", "countType": "sinceImagePushed",
                     "countUnit": "days", "countNumber": 7 },
      "action": { "type": "expire" }
    },
    {
      "rulePriority": 2,
      "description": "Keep the 10 newest images",
      "selection": { "tagStatus": "any", "countType": "imageCountMoreThan", "countNumber": 10 },
      "action": { "type": "expire" }
    }
  ]
}
```

ECR's console can preview a policy and show which images it would delete; use it before applying a
new policy to a busy repository.

## Image scanning

> **Key idea:** **basic scanning** checks the image's **operating system** packages; **enhanced scanning** uses **Amazon Inspector** for language packages too, continuously.

An image carries an operating system and libraries, and new security flaws are found in them all
the time. ECR can scan images against public lists of known flaws (**CVEs**):

- **Basic scanning** checks operating system packages, on push or when you ask.
- **Enhanced scanning** hands the work to **Amazon Inspector**, which also checks programming
  language packages, such as the API's npm libraries, and can rescan continuously as new flaws
  are published. Inspector is charged separately.

Scanning is set for the whole **registry**, with filters that pick repositories. Setting it per
repository still works but is deprecated.

## Try it

You need Docker on your computer and the AWS CLI signed in as your administrative user.
**Cost:** ECR charges a small amount per GB stored per month; the café image is tens of MB.

**Step 1. The image.** In a folder `cafe-api`, save the API and a `Dockerfile`. The base image comes
from **Amazon ECR Public**, AWS's public registry, which also mirrors Docker's official images:

```javascript
// cafe-api/server.js
const http = require("node:http");
const os = require("node:os");
const menu = [{ id: "latte", name: "Latte", price: 3.5 }, { id: "tea", name: "Tea", price: 2.2 }];
http.createServer((req, res) => {
  res.setHeader("x-served-by", os.hostname());
  if (req.url === "/health") { res.writeHead(200); return res.end("ok"); }
  const ok = req.method === "GET" && req.url === "/menu";
  res.writeHead(ok ? 200 : 404, { "content-type": "application/json" });
  res.end(ok ? JSON.stringify({ shop: "Corner Café", items: menu }) : "{}");
}).listen(process.env.PORT || 8080);
```

```docker
# cafe-api/Dockerfile
FROM public.ecr.aws/docker/library/node:24-alpine
WORKDIR /app
COPY server.js .
USER node
EXPOSE 8080
CMD ["node", "server.js"]
```

The container runs as the unprivileged `node` user, so it listens on 8080 rather than 80.

**Step 2. The repository, with immutable tags.**

```bash
export AWS_REGION=eu-west-1
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
REGISTRY="$ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com"
aws ecr create-repository \
  --repository-name cafe-api \
  --image-tag-mutability IMMUTABLE \
  --tags Key=Project,Value=cafe
```

**Step 3. Scan on push for the café's repositories.**

```bash
aws ecr put-registry-scanning-configuration \
  --scan-type BASIC \
  --rules 'scanFrequency=SCAN_ON_PUSH,repositoryFilters=[{filter=cafe-*,filterType=WILDCARD}]'
```

**Step 4. Sign in, build, tag and push.** `--platform linux/amd64` builds for the x86 processors
lesson 14.3 runs on, even on an Arm laptop:

```bash
aws ecr get-login-password | docker login --username AWS --password-stdin "$REGISTRY"
docker build --platform linux/amd64 -t cafe-api:1.0.0 .
docker tag cafe-api:1.0.0 "$REGISTRY/cafe-api:1.0.0"
docker push "$REGISTRY/cafe-api:1.0.0"
```

**Step 5. Check the image and its scan.**

```bash
aws ecr describe-images --repository-name cafe-api \
  --query 'imageDetails[].[imageTags[0],imagePushedAt]' --output table
aws ecr wait image-scan-complete --repository-name cafe-api --image-id imageTag=1.0.0
aws ecr describe-image-scan-findings --repository-name cafe-api \
  --image-id imageTag=1.0.0 --query 'imageScanFindings.findingSeverityCounts'
```

The table shows `1.0.0`. The scan prints counts per severity, or nothing if no known flaws were
found. Now try pushing `1.0.0` again after changing `server.js`: the push fails, because the tag is
immutable.

**Step 6. The lifecycle policy.**

```bash
aws ecr put-lifecycle-policy --repository-name cafe-api \
  --lifecycle-policy-text file://lifecycle.json
```

Keep the repository and the image: lesson 14.3 runs them. To delete it later, with every image in
it, use `aws ecr delete-repository --repository-name cafe-api --force`.

> **You might think:** "A clean scan means the image is safe."
>
> **Actually:** a scan only finds flaws that are already **known**, in the packages it can see.
> Basic scanning doesn't look at the API's npm libraries at all. Rebuild images regularly so they
> pick up fixed base images.

## Common mistakes

- **Pushing to the wrong Region.** The registry name contains the Region; ECS pulls from its own.
- **`latest` as the only tag.** You can't tell which code is running or roll back to a version.
- **An expired login.** ECR's troubleshooting guide lists an expired token among the causes of
  "no basic auth credentials" and HTTP 403 errors: run `get-login-password` again.
- **Building on an Arm laptop for x86 tasks.** The image's processor architecture must match the
  task's, or the container can't start.
- **No lifecycle policy.** Old images pile up and keep costing money.

## Recap

- ECR is AWS's container registry: one private registry per account and Region, one repository per
  image.
- An image name is registry / repository : tag; immutable tags always mean the same image.
- `get-login-password` gives Docker a 12-hour password based on your AWS sign-in.
- Lifecycle policies expire old images; registry scanning finds known flaws, basic or enhanced.

**You now know how to store the café's image in AWS.** Next, lesson 14.3 runs it on ECS and Fargate.
