# AWS Learn: Authoring Contract (guided format)

Every lesson and quiz question in this course follows this contract. Facts were checked on
**2026-12-03** against the AWS documentation (read as Markdown, `.md` URLs), the **AWS CLI 2.43.2**
help, **cfn-lint 1.61.0**, **aws-cdk-lib 2.278.0** (`cdk synth`) and **Node.js 24**. Re-check a fact
before editing a lesson that states it, and update the date here.

## Audience and format

- Beginners who can use a terminal and read a little JavaScript. Every term is explained the first
  time it appears; a term taught later gets a pointer to its lesson.
- Guided format of the shared course shell: `content/topics.json` (chapters with `track`), one
  Markdown file per lesson, `content/glossary.json`, `quiz/questions.json` (at least 8 per chapter),
  `content/legacy.json` (the 24 lessons of the old React app).
- **Generated files** come from `revamp/outline.json`, `revamp/quiz/<chapter>.json` and
  `revamp/glossary/<chapter>.json`; run `python revamp/build.py` after editing them. The 96 old
  bite slugs are `aliases` in front matter and must match the outline (the build script checks).
  A glossary term is defined in one chapter only.
- Front matter: `slug`, `title` (a noun), `topic`, `kind` (`concept`, `task`, `build`,
  `troubleshoot`), `summary` and `goal` (≤160 chars), `requires`, `api` (≤3 items, ≤40 chars each),
  `aliases`, `tags`, `related` (≤4).
- Sections: concept = `## Why you need it` … noun headings … `## Common mistakes` … `## Recap`; task
  adds `## Try it`; build = `What you'll build / Steps / Check your work / Recap`; troubleshoot =
  `What you see / Why it happens / How to fix it / Recap`.
- Each section opens with `> **Key idea:** … **bold word** …`; myths as `> **You might think:**` /
  `> **Actually:**`; close with "**You now know …** Next, lesson X …".
- Code blocks ≤25 lines; the first line names the file where there is one (`// trust-policy.json`,
  `# cafe-ec2/user-data.sh`). Commands are Bash (CloudShell or local); PowerShell only where it
  differs (line breaks, lesson 2.5).
- At 375 px: tables of ≤3 short columns (each cell has 1rem of padding on each side and inline code
  doesn't wrap); long ARNs, policy names, URLs and one-liners go in a `text` block, not inline;
  sequence diagrams start with `@steps`, have ≤3 actors and no self-arrows.
- No prices. No output that wasn't produced locally or shown by AWS's docs.

## Running example

**Corner Café's ordering app** moves to AWS, Region `eu-west-1`, every resource tagged
`Project=cafe`: the menu page as an S3 static website (5.3), the Node.js API on EC2 (6.2) behind
`cafe-alb` with `cafe-api-asg` (7.2–7.3), the nightly report `cafe-nightly-report` on Lambda (8.2–8.3),
photos in `cafe-photos-7f3a` (9.2), orders in RDS for PostgreSQL `cafe-db` with its password in
Secrets Manager (10.2, 13.1), the network `cafe-vpc` (11.x) with the security-group chain
`cafe-alb-sg` → `cafe-api-sg` → `cafe-db-sg`, the instance role `cafe-api-role` (4.4, 12.2), all
together in 13.3. Track 3 adds containers (`cafe-cluster`), DynamoDB (`cafe-loyalty`), messaging
(`cafe-orders`, `cafe-order-placed`, `cafe-events`), monitoring (`cafe-alerts`, `cafe-alb-5xx`),
CloudFormation and the CDK, GitHub Actions with OIDC (`cafe-deploy-role`), Route 53 and CloudFront,
KMS (`alias/cafe`), governance, reliability and the final project (`cafe-prod`, 24.3 and 24.4).
Learners sign in as an IAM user with `aws login` (2.3, 2.5), not IAM Identity Center, because
creating an organization ends the free plan (22.1).

## Verification contract (local lab + docs)

No AWS account was used, so:

- Every `aws` command and option is checked against `aws <service> <command> help` of the AWS CLI
  installed from AWS's signed MSI. The CLI accepts abbreviated options, so option names are compared
  exactly. Each command is then run against an unreachable endpoint (`--endpoint-url
  http://127.0.0.1:9`): a well-formed command fails only with "Could not connect".
- Every CloudFormation template passes cfn-lint; the CDK app synthesizes with `cdk synth`; GitHub
  workflows parse as YAML and use the current major version of each action.
- The café's Node.js code (API, Lambda handlers, SDK v3 calls, OpenTelemetry example) runs locally.
  Lesson 15.2's DynamoDB commands were checked against the dead endpoint, not DynamoDB Local; its
  outputs come from the docs.
- Output from commands that talk to AWS appears only where the docs show it.
- A behaviour claim needs a sentence in AWS's docs (or GitHub's docs for GitHub features); if none
  is found, the lesson leaves it out.

## Where volatile facts live

| Fact | Lessons |
|---|---|
| Two sign-up paths ("new" vs. "advanced"); free plan credits; account closes when the plan ends | 2.2, 5.1 |
| `aws login` (CLI ≥ 2.32.0) | 2.5 |
| European Sovereign Cloud partition; opt-in Regions | 3.1 |
| Budgets include credits by default (`IncludeCredit`) | 5.2 |
| Support plans: Developer, Business and Enterprise On-Ramp end 1 January 2027 | 5.1 |
| Amazon Linux 2 end of support; AL2023 `nodejs24`; free-plan instance types | 6.2, 6.3 |
| Public IPv4 charged hourly; free plan excludes Savings Plans and Reserved Instances | 6.4, 22.2 |
| App Runner closed to new customers; ECS Express Mode; Elastic Beanstalk AL2 retirement | 6.1, 14.1, 14.3 |
| Lambda Event Functions, Web Functions and MicroVMs; 1,800 s timeout | 8.1, 8.4, 8.5 |
| S3 50 TB objects; account regional namespace; Snow devices closed to new customers | 9.1, 9.2 |
| RDS free-plan classes; PostgreSQL 18 availability; no read replica with a managed password | 10.2, 10.3 |
| SQS 1 MiB messages; EventBridge Custom Event Bus vs. Classic | 16.2, 16.4 |
| X-Ray SDKs and daemon in maintenance mode (25 February 2026); CloudTrail Lake closed to new customers | 17.4, 17.5 |
| CloudWatch Logs Essentials class; drift-aware change sets; CDK default removal policy | 17.2, 18.3, 18.4 |
| GitHub OIDC `sub` format for repositories created after 15 July 2026; no thumbprint | 19.1 |
| Route 53 AZ-affinity routing; CloudFront flat-rate plans | 20.1, 20.2 |
| New Security Hub (GA 2 December 2025) and Security Hub CSPM; WAF protection packs | 21.3 |
| Organizations ends the free plan and its credits | 22.1 |
| AI/ML and analytics names (SageMaker AI, Quick Sight) | 2.1 |
| CLF-C02 task statements (checked 3 December 2026) | README |
