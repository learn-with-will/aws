---
slug: github-actions-and-aws
title: "GitHub Actions and AWS"
topic: ci-cd
kind: task
summary: "Let GitHub Actions sign in to AWS with no stored key: an OIDC identity provider, a role that trusts one repository and environment, and id-token: write."
goal: "Explain CI/CD pipelines, create an IAM OIDC provider for GitHub, write a trust policy on the sub claim, and run a workflow that assumes the role."
requires: [iam-roles, least-privilege, a-leaked-access-key]
api: ["aws iam create-open-id-connect-provider", "aws iam create-role"]
aliases: []
tags: [ci-cd, github-actions, oidc, iam-roles, sts]
related: [deployment-workflows, iam-roles, a-leaked-access-key, least-privilege]
---
## Why you need it

> **Key idea:** a pipeline deploys every change the **same way**, and it needs AWS permissions **without** a stored key.

Until now, every change to the café went out from someone's terminal: build the package, copy it to
S3, start an instance refresh. That works until the person who knows the steps is on holiday, or
deploys from a laptop with an old copy of the code. A **pipeline** runs the same steps for every
change, in the same order, on a clean machine.

The pipeline needs AWS permissions. The obvious way, an IAM user's access key saved as a secret in
GitHub, is exactly the long-lived key lesson 13.2 warned about. This lesson connects GitHub to AWS
with a role instead, so no key exists to leak.

## Pipelines

> **Key idea:** **CI** builds and tests every change; **CD** delivers the tested change to an environment.

**Continuous integration (CI)** means every push is built and tested automatically, so a broken
change is caught within minutes. **Continuous delivery (CD)** goes on to deploy the tested result,
often first to a test environment and, after an approval, to production. Together they're called
**CI/CD**, and the steps that run them a **pipeline**.

Two common ways to run the café's pipeline:

- **GitHub Actions** runs **workflows**, YAML files in the repository's `.github/workflows` folder.
  A workflow has **jobs**, and each job runs **steps** on a fresh virtual machine called a runner.
- **AWS CodePipeline** models the release stages inside AWS. It connects to GitHub through a
  **connection**, builds and tests with **AWS CodeBuild**, a managed build service, and can deploy
  with CloudFormation, ECS and other services.

The café's code already lives on GitHub, so this chapter uses GitHub Actions. The way it signs in to
AWS is the same idea CodePipeline uses inside AWS: a role, not a key. The CI/CD Pipelines course
covers pipeline design in depth.

## Signing in without a key

> **Key idea:** GitHub gives each job a short-lived **OIDC token**; AWS STS swaps it for **temporary credentials** of a role.

**OpenID Connect (OIDC)** is a standard way for one system to prove who someone is to another.
GitHub runs an OIDC provider at `token.actions.githubusercontent.com`. A job that's allowed to can
ask it for an **ID token**: a signed statement such as "this is a job in repository
`cornercafe/cafe-api`, deploying to environment `production`", with an expiry time.

AWS trusts that provider once you register it in IAM as an **IAM OIDC identity provider**. After
that, a role's trust policy (lesson 4.4) can name it:

```sequence
@steps
actor r: Runner | GitHub Actions job @neutral
actor s: AWS STS | checks the token @primary
actor a: AWS | the café's account @blue
note r: gets an ID token from GitHub
r -> s: AssumeRoleWithWebIdentity
note s: trust policy: aud and sub match?
s -> r: temporary credentials (1 hour)
r -> a: aws cloudformation deploy …
```

The credentials last one hour by default and exist only inside that job. There's nothing to rotate,
and nothing in the repository's secrets for anyone to copy.

The IAM docs note that you don't need to supply a certificate **thumbprint** for GitHub's provider:
AWS verifies its TLS certificate against its library of trusted certificate authorities, and IAM
fetches a thumbprint by itself if you leave it out.

## The trust policy

> **Key idea:** the **`aud`** condition says the token is meant for AWS STS; the **`sub`** condition says **which repository and environment** may use the role.

The ID token carries **claims**. Two matter for the trust policy:

- **`aud`** (audience) is `sts.amazonaws.com` when the token is requested for AWS.
- **`sub`** (subject) names where the job runs. When a job references an **environment**, GitHub
  builds it as `repo:OWNER/REPO:environment:NAME`. Without one, it ends in the branch instead, such
  as `:ref:refs/heads/main`.

GitHub changed the subject format in 2026. Repositories created after 15 July 2026 use an
**immutable** subject that also contains the owner's and repository's numeric IDs, such as
`repo:cornercafe@123456/cafe-api@456789:environment:production`. A renamed or transferred repository
switches to it too, and older ones can opt in. The IDs stop someone from re-creating a deleted
repository with the same name and inheriting your trust.

> **You might think:** "Trusting GitHub's provider is enough; the repository name is a detail."
>
> **Actually:** without a `sub` condition, *any* repository on GitHub could assume the role. IAM
> refuses a GitHub trust policy whose `sub` condition is missing or only a wildcard.

## Try it

You need the AWS CLI signed in as your administrative user, a GitHub repository of your own, and
Bash. In this chapter **`cornercafe/cafe-api` stands for your repository**: replace `cornercafe` with
your user or organization name. IAM roles and OIDC providers have no charge.

**Step 1. An environment in GitHub.** In the repository, open **Settings**, then **Environments**,
and create an environment named `production`. Lesson 19.2 adds reviewers to it.

**Step 2. The repository's IDs.** For a public repository, the GitHub API shows them; the first
`"id"` is the repository's, the second its owner's:

```bash
OWNER=cornercafe
REPO=cafe-api
curl -s "https://api.github.com/repos/$OWNER/$REPO" | grep -m 2 '"id"'
```

For a private repository, run `gh api repos/$OWNER/$REPO` with the GitHub CLI instead. The
repository's settings also show which subject format it uses.

**Step 3. The OIDC provider**, once per account:

```bash
export AWS_REGION=eu-west-1
aws iam create-open-id-connect-provider \
  --url https://token.actions.githubusercontent.com \
  --client-id-list sts.amazonaws.com \
  --tags Key=Project,Value=cafe
```

**Step 4. The trust policy.** Save it as `github-trust-policy.json`, with your account ID and the
two IDs from step 2. If your repository was created before 15 July 2026 and hasn't opted in, drop
the `@…` parts.

```json
// github-trust-policy.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Federated": "arn:aws:iam::111122223333:oidc-provider/token.actions.githubusercontent.com"
      },
      "Action": "sts:AssumeRoleWithWebIdentity",
      "Condition": {
        "StringEquals": {
          "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
          "token.actions.githubusercontent.com:sub": "repo:cornercafe@123456/cafe-api@456789:environment:production"
        }
      }
    }
  ]
}
```

**Step 5. The role.** It has no permissions yet; lesson 19.2 adds what a deployment needs.

```bash
aws iam create-role \
  --role-name cafe-deploy-role \
  --assume-role-policy-document file://github-trust-policy.json \
  --tags Key=Project,Value=cafe
```

**Step 6. The workflow.** Commit this file to the repository's default branch:

```yaml
# .github/workflows/whoami.yml
name: whoami
on: workflow_dispatch
permissions:
  id-token: write
  contents: read
jobs:
  whoami:
    runs-on: ubuntu-latest
    environment: production
    steps:
      - uses: aws-actions/configure-aws-credentials@v6
        with:
          role-to-assume: arn:aws:iam::111122223333:role/cafe-deploy-role
          aws-region: eu-west-1
      - run: aws sts get-caller-identity
```

`permissions: id-token: write` lets the job request the ID token; without it, the action can't use
OIDC. `environment: production` puts the environment into the `sub` claim.

**Step 7. Check.** In the repository's **Actions** tab, choose **whoami**, then **Run workflow**. The
last step prints an ARN like `arn:aws:sts::111122223333:assumed-role/cafe-deploy-role/GitHubActions`:
the job is working as the role, and `GitHubActions` is the action's default session name.

Keep the provider and the role for lesson 19.2. To remove them later, run
`aws iam delete-role --role-name cafe-deploy-role`, then delete the provider by its ARN with
`aws iam delete-open-id-connect-provider --open-id-connect-provider-arn …`.

## Common mistakes

- **An access key in the repository's secrets.** Use the OIDC role; delete the key.
- **No `id-token: write`.** The job can't request a token, and the action fails before calling AWS.
- **A `sub` that doesn't match.** Old format vs. immutable format, a different environment name, or
  a branch instead of an environment: STS answers "Not authorized to perform
  sts:AssumeRoleWithWebIdentity".
- **Trusting a whole organization.** Narrow the role to one repository and one environment.

## Recap

- CI builds and tests every change; CD deploys it; a pipeline runs the steps.
- GitHub Actions and AWS CodePipeline both work; the café uses GitHub Actions.
- GitHub's ID token is exchanged with AWS STS for one hour of a role's credentials.
- The trust policy checks `aud` (`sts.amazonaws.com`) and `sub` (repository and environment).
- New repositories use an immutable `sub` with numeric owner and repository IDs.

**You now know how a GitHub workflow signs in to AWS without a key.** Next, lesson 19.2 gives the
role its permissions and builds the deployment workflow, with a review before production.
