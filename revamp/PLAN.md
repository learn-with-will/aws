# AWS course: revamp plan

Draft, 2026-12-03. Goal: rebuild the AWS course in the same **guided** format as the Docker,
Kubernetes and Azure revamps (all live since 2026-12-01/02): an ordered path in tracks and
chapters, chapters and lessons named by nouns, lessons that are easy to read, every command and
template checked against the official AWS docs (and run where that is possible without an AWS
account), and nothing invented.

**Status: approved 2026-12-03 with every recommended decision in §7 (1b local lab, 2 IAM user +
`aws login`, 3 EC2 + ALB + Auto Scaling and keep 8.5, 4 `eu-west-1`, 5 RDS for PostgreSQL, 6 85
lessons, 7 CLF-C02 table, 8 Node.js + Bash, 9 Corner Café). Steps 0–3 done (see "Step 0
results" below): outline and samples approved, Track 1 (chapters 1–5, 18 lessons) checked in;
Track 2 (chapters 6–13, 33 lessons) and Track 3 (chapters 14–24, 35 lessons) written: 86 lessons,
403 questions; strict validation passes. The final project was split into 24.3 (infrastructure)
and 24.4 (edge, operations, CI/CD and review), so the course has 86 lessons, not 85. Step 6 done
(home copy, README with every CLF-C02 task statement mapped, guided authoring prompt; gaps in 3.7,
3.8, 4.1–4.3 filled in 2.1, 5.1, 6.4 and 22.2). Step 7: all 172 page checks (86 × light/dark) pass
at 375 px; 88 alias URLs + 8 bites that kept their slug, 24 old React URLs and their /quiz URLs
redirect (136 checks, 0 bad); bite and old React progress carry over. Waiting for approval to
publish (step 8).** Work happens in
the worktree `aws-revamp` (branch `revamp/topics`); the live course and the local `aws/` checkout
are untouched.

### Step 0 results (2026-12-03)

- **Lab** (session scratchpad, nothing installed on the machine): AWS CLI **2.43.2** from the
  official MSI (Authenticode signature checked: Amazon Web Services, Inc.), extracted with
  `msiexec /a` (no admin rights), run through a wrapper with its own config files and dummy
  credentials; **cfn-lint 1.61.0** in a Python venv (pip needs `--use-feature=truststore` here,
  because Python doesn't trust this machine's TLS chain; verification stays on). The CDK,
  DynamoDB local and the SDK v3 type packages are installed when chapters 13, 15 and 18 need them.
- **CLI checks work:** a misspelled option is rejected before any network call ("Maybe you meant
  --filters"), a correct command stops at "Could not connect to the endpoint URL". One trap: the
  CLI also accepts **shortened option names** (`--filter` for `--filters`), so lessons are checked
  for full option names against `help` as well.
- **AWS docs serve Markdown** (the page URL with `.md` instead of `.html`), so facts are read from
  the page text itself.
- **Facts corrected:** the X-Ray SDKs and daemon are in **maintenance mode since 25 February 2026
  with no end date** (not "end of support 25 February 2027"); the free plan's EC2 types now also
  include `t8i.micro`, `t8i.small`, `t9g.micro`, `t9g.small`; Lambda now has `nodejs26.x`
  (deprecation 30 April 2029) and `python3.15`; web functions use **revisions** and **endpoints**
  (`aws lambda-web …`, HomeRegion / MultiRegion / PerRegion).
- **Facts confirmed:** free plan (USD 100 + up to 100 in credits, ends after six months or when
  the credits run out, then the **account closes**, content kept 90 days); joining AWS Organizations
  or setting up Control Tower upgrades the account to the paid plan and **the free-tier credits
  expire immediately** (IAM Identity Center docs); `aws login` needs CLI 2.32.0+ and
  `SignInLocalDevelopmentAccess`, sessions refresh for up to 12 hours; App Runner closed to new
  customers, ECS Express Mode recommended; Amazon Linux 2 end of support 30 June 2026, AL2023
  supported until 30 June 2029; Developer and Business Support end 1 January 2027 (Enterprise
  On-Ramp too), Business Support+ from USD 29 a month; CLF-C02 domains 24/30/34/12 %; web functions
  launched in us-east-1, us-east-2, us-west-2, ap-northeast-1 and **eu-west-1** (AWS What's New
  post).
- **Found while writing Track 1:** AWS now has **two sign-up paths**. "Sign up for AWS (new)"
  (projects, Builder ID or social login, no root user, no console IAM users, no choice of Region,
  spend limits) and "Sign up for AWS (advanced)" (the classic account). The course uses the
  advanced path; 2.2 explains both. IAM user creation docs note the new experience can't create
  IAM users with console access.
- **Found while writing Track 2:** Lambda now has three forms (Event Functions, Web Functions,
  MicroVMs); the event-function timeout is up to 1,800 s; S3 objects up to 50 TB, plus an account
  regional bucket namespace; Snow devices closed to new customers; Elastic Beanstalk AL2 platforms
  retired; ELB for Envoy; EBS Adaptive and Multi-AZ volumes; Database Savings Plans; the free plan
  excludes Savings Plans and Reserved Instances; RDS can't create a read replica of an instance
  whose password it manages in Secrets Manager. 13.3 uses one zonal NAT gateway plus an S3
  gateway endpoint (Secrets Manager and Systems Manager need a way out).
- **Found while writing Track 3:** SQS messages up to 1 MiB; EventBridge's new Custom Event Bus
  (Sept 2026, `aws eventsv2`) beside Classic buses; ECR scanning set at registry level; EKS 14 +
  12 months support; CloudTrail Lake closed to new customers (31 May 2026); CloudWatch Logs
  Essentials class; drift-aware change sets; CDK default removal policy RETAIN; GitHub OIDC `sub`
  with numeric IDs for repositories created after 15 July 2026, no thumbprint needed; Route 53
  AZ-affinity routing; CloudFront flat-rate plans; new Security Hub (GA 2 Dec 2025) and Security
  Hub CSPM; WAF "protection packs". 15.2 was not run against DynamoDB Local (the auto-mode
  classifier blocked starting Java); its outputs come from the docs.
- **Still to check, per chapter as it is written** (as in the Azure revamp): the rest of the list
  under "To check at step 0" in §5.

---

## 1. Where the course is today

| | Today (live, `origin/main` = `9385854`, 2026-11-17) | After the revamp |
|---|---|---|
| App | content-only repo on the shared shell, `bites` format | same shell, `format: "guided"`, with `tracks` and `kinds` (like Docker, Kubernetes and Azure) |
| Structure | 11 topics of 6–17 bites, no tracks | 3 tracks, 24 chapters |
| Lessons | 96 bites of 363–631 words (48.2k words, 3–4 min each) | 85 lessons of about 900–1,200 words (6–8 min) |
| Lesson frame | *In one line / The idea / See it / Go deeper / Watch out / Remember* | *Why you need it* → noun sections → *Common mistakes* → *Recap* |
| Kinds | concept 39, technique 24, tool 13, pattern 13, api 5, pitfall 2 | Concept, How-to, Project, Fix it |
| Quiz | 156 questions (10–12 per topic, 24 for the first and 30 for the last): 91 single-choice, 24 fill-blank, 20 multiple-choice, 17 match-pair, 4 ordering | about 300 (at least 8 per chapter), each checked against the new text |
| Glossary | none | `content/glossary.json`, about 200 terms |
| Examples | names change from bite to bite (`ProcessOrderFunction`, `alice`, `Developers`, `analytics-data`, `my-app-prod-assets-2026`); placeholder IDs such as `sg-0123456789abcdef0`, and `sg-web-id` (not a valid ID) | one running example: Corner Café's ordering app (see §3) |
| Code | the same hard-coded image ID `ami-0c55b159cbfafe1f0` in 5 bites and on the home page, paired with Graviton (Arm) types `t4g.micro`, `t4g.nano` and `c6g.xlarge`, though image IDs differ per Region and an image is built for one architecture; Lambda code in Python while the café's API is Node.js in every other course; 41 bites have command lines over 80 characters (9 over 110), too wide for a phone | Amazon Linux 2023 from its public SSM parameter; one option per line with `\`, at most 25 lines per block; every command and template checked (see §5) |
| Diagrams | box-drawing ASCII art in 7 bites | stepped diagrams and small tables where they help |
| Currency | no lesson says which date or CLI version it describes; the authoring prompt says "verified 2026-08-26" | facts checked on docs.aws.amazon.com as of December 2026; every version- or date-dependent claim says so (see §5) |

**Problems found (the same kind Docker, Kubernetes and Azure had, plus one of its own):**

- **Wording.** Bites read like reference notes. IAM opens with "the global control plane that
  governs who can sign in (authentication) and what permissions they have (authorization)". The
  very first bite, `cloud-computing-essentials`, runs `aws sts get-caller-identity` and
  `aws ec2 describe-instances --query "Reservations[*].Instances[*]..."` before the CLI, IAM or EC2
  is taught.
- **Pasted filler (new in this course).** Twelve paragraphs that have nothing to do with the bite
  they sit in are pasted again and again into *Go deeper*: one about "automated alerting via
  CloudWatch Alarms and AWS Health events" is in **73 of the 96 bites**; others about the
  Well-Architected Tool (16 bites), Control Tower landing zones (14), mixed-instance Auto Scaling
  groups (all 8 EC2 bites, including the one about key pairs), Fault Injection Simulator (8),
  policy as code (8), and six more in 4–6 bites each: about 160 pasted paragraphs that teach
  nothing.
- **Topics are buckets, not steps.** The last topic has 17 bites mixing containers, pricing, KMS,
  Secrets Manager, GuardDuty/WAF/Shield, four Well-Architected bites and the capstone. Budgets are
  in topic 1 but pricing and Cost Explorer come last of all.
- **The same idea in several places.** The Well-Architected Framework in 4 bites (overview, six
  pillars, trade-offs, "verifying"); the shared responsibility model in 3; the EC2 pricing models
  in both `ec2-pricing-models` and `cost-optimization-levers`.
- **Wrong or out of date** (checked today, see §5):
  - `aws-free-tier` teaches the legacy program (12 months, 750 hours of `t2.micro`/`t3.micro`).
    Accounts created since 15 July 2025 get credits and a six-month free plan instead.
  - `aws-cli-fundamentals` teaches `aws configure` with long-term access keys. Since AWS CLI 2.32.0,
    `aws login` uses your console sign-in and no keys.
  - `cloudformation-templates` says `AWSTemplateFormatVersion` "must be specified" (it is optional;
    the bite's own *Watch out* says only `Resources` is required) and announces "five primary
    sections" before listing six.
  - Nothing mentions Amazon Linux 2's end of support (30 June 2026), the X-Ray SDKs' maintenance
    mode (since 25 February 2026), App Runner closing to new customers (30 April 2026), Lambda runtime
    deprecations, or the end of Developer and Business Support (1 January 2027).
- **Pitfalls and API references as lessons.** 2 *pitfall* and 5 *api* bites belong in *Common
  mistakes* sections or in a few real *Fix it* lessons.
- **No running example.** The learner never sees one app go from one server to a secured,
  monitored, automated production setup.
- **Gaps** (searched across all bites): no CI/CD at all (GitHub Actions appears in 0 bites); no
  lesson on AWS Organizations or IAM Identity Center; no CDK or SAM hands-on; no Cloud Adoption
  Framework or migration strategies, no Support plans or Trusted Advisor (both in the Cloud
  Practitioner exam); Lightsail, FSx, DataSync, Storage Gateway, Snow devices, Local Zones and
  Wavelength are never mentioned.

**Repository notes.** The local `aws/` checkout is on `main` = `origin/main` (`9385854`), clean. The
only other remote branch, `claude/aws-learning-portal-6hqy91` (`224f65d`, the React app the
cloud agent built), is an ancestor of `main`: nothing unmerged. `.github/workflows/deploy.yml`
already calls the shell's reusable workflow. Progress from the old React app is stored under
`aws-learning-progress` with ids `lesson-01` … `lesson-24` (`content/legacy.json` maps them to
bites today). `prompts/aws-authoring-prompt.md` describes the bites-era rules (Python and boto3,
`us-east-1` placeholders). The portal card still says "five-minute bites … 96 short lessons",
Beginner, 8 hours.

---

## 2. Rules for every lesson (as in the Docker, Kubernetes and Azure revamps)

- **Chapter and lesson titles are nouns** (*Regions*, *IAM roles*, *Auto Scaling groups*), never
  commands, questions or "Pitfall: ..." titles.
- **One lesson covers one small topic in full, and each idea is taught once.** Later lessons link
  back instead of re-explaining (roles are taught in 4.4; 8.2, 12.2 and 19.1 only use them). Each
  new lesson lists the old bite slugs it replaces in `aliases`, so every old link and every
  learner's progress keeps working.
- **Length:** 900–1,200 words (6–8 minutes). If a topic needs more, split it; never pad. No
  *Go deeper* filler: a paragraph that doesn't serve the lesson's one outcome is cut.
- **Frame:** *Why you need it* (a real problem at the café) → sections named by nouns, each
  starting with `> **Key idea:** ... **one bold word** ...` → *Common mistakes* (1–5) → *Recap*
  (3–6 points) → closing line "**You now know ...** Next, ...". How-to lessons have a `## Try it`;
  projects use the fixed project sections; Fix-it lessons use *What you see / Why it happens / How
  to fix it / Recap*.
- **Plain language:** every term is explained in normal words the first time it appears; no lesson
  uses a term that a later lesson teaches. `> **You might think:** / > **Actually:**` for the
  classic myths, each "Actually" backed by a sentence in the docs: "the cloud is always cheaper",
  "the root user is the admin account to work with", "stopping an instance stops the bill" (its
  volumes are still billed), "AWS is responsible for securing my data", "serverless means there
  are no servers", "Multi-AZ is a backup", "a security group and a network ACL do the same job",
  "a budget stops spending".
- **Dates and versions:** AWS has no single version number, so every claim that can change says
  when it was true ("as of December 2026"), names the tool version where it matters ("AWS CLI
  2.4x", `nodejs24.x`), and gives dates for retirements and deprecations. Each such fact goes into
  the "where volatile facts live" table of the authoring prompt (step 6).
- **No prices and no counts that age.** Prices differ by Region and change often: lessons say which
  option is free, covered by credits, or charged by the hour, and why something costs more, and
  link the Pricing Calculator. No invented numbers of any kind; no "200+ services" or "N Regions";
  a limit or discount is quoted only with its page.
- **CLI first, console where it helps:** commands are repeatable and checkable; console steps only
  where AWS expects them (sign-up, root MFA, the first administrative user, 2.2–2.4) or where the
  CLI is awkward, described with the console's current labels. No screenshots.
- **Cost safety:** the budget comes in 5.2, before anything costs money. Every hands-on lesson says
  in words what its resources cost (free, covered by free-plan credits, charged per hour like a
  load balancer, a NAT gateway or a public IPv4 address), says when a step is not available on the
  free plan, and ends by deleting what it created.
- **Visuals only where they help:** stepped diagrams (`@steps`, at most 3 actors) for how IAM
  decides a request, a zone failure, an ALB health check taking an instance out, a Lambda
  invocation (init, invoke, shutdown), an instance getting credentials from IMDS, an SQS message
  through its visibility timeout, and GitHub signing in to AWS with OIDC; small tables (at most 3–4
  short columns) instead of ASCII boxes.
- **Code blocks:** files start with their path (`// server.js`, `// trust-policy.json`,
  `# template.yaml`, `# .github/workflows/deploy.yml`) and the shell turns that line into a file
  tab, as in the Azure course; terminal commands are `bash` blocks, one option per line, at most 25
  lines. Output goes in a `text` block, only where it was produced or where the docs show it (see
  §5).

---

## 3. The running example: Corner Café's ordering app

The same café as the Angular, Docker, Kubernetes, Azure, Clean Architecture and Kafka courses. Its
ordering app runs on a small server in the back office: when that server breaks at lunchtime,
nobody can order; a holiday rush is more than it can take; a second shop is opening; and the owner
wants to know what IT costs each month. Moving to the cloud is the answer this course follows (the
Azure course tells the same story on Azure; neither needs the other).

- **The app** (the same as in the Docker course, but nobody needs that course except for chapter
  14): `web`, the menu page and order form (static files); `api`, a small **Node.js** program
  (`node:http` plus `pg`: `GET /menu`, `POST /orders`, `GET /health`); `db`, **PostgreSQL**.
  Lessons give the few files they need.
- **Where each part lands:** the menu page as a static website in an S3 bucket (5.3), private again
  behind CloudFront later (20.2); the API first on one EC2 instance (6.2, "lift and shift"), then
  on two instances behind an Application Load Balancer (7.2) in an Auto Scaling group for the lunch
  rush (7.3), and once as a Lambda web function to compare (8.5); orders in RDS for PostgreSQL
  (10.2); menu photos in S3 (9.2) and old receipts kept, archived and locked (9.3, 9.4); the nightly
  sales report as a Lambda function on a schedule (8.2, 8.3); the API's own role and the database
  password in Secrets Manager (12.2, 13.1). Track 2 ends with all of it together (13.3).
- **Track 3 grows it:** the café's container image on ECS and Fargate (14.3), loyalty stamps in
  DynamoDB (15), orders flowing to the kitchen through SQS, SNS and EventBridge (16), metrics,
  logs, alarms and traces (17), everything in CloudFormation and the CDK (18), deployed by GitHub
  Actions without stored keys (19), CloudFront and Route 53 (20), encryption and threat detection
  (21), accounts and costs (22), backups and disaster recovery (23), and the final project (24.3).
- **Names:** a `cafe-` prefix plus tags `Project=cafe`, `Environment=dev|prod`, `Owner`:
  `cafe-api` (instances), `cafe-api-sg`, `cafe-alb`, `cafe-api-tg`, `cafe-api-lt`, `cafe-api-asg`,
  `cafe-db`, `cafe-nightly-report`, `cafe-vpc`, `cafe-api-role`; bucket names are global, so
  `cafe-menu-<suffix>` and `cafe-photos-<suffix>`. One Region (decision 4), kept in an
  `AWS_REGION` variable so learners can pick their own.
- **Pressure points:** the back-office server that dies at lunch (1.1), the root user's password
  in a notebook (2.2), a surprise bill (5.2, 6.4, 11.2), a data-center outage (3.2), the manager
  who should only read (4.2), the lunch rush (7.3), 502 errors after a deploy (7.4), a deleted menu
  photo (9.4), a bucket made public by mistake (9.5), the API that can't reach the database
  (11.4), `AccessDenied` (12.3), the access key pushed to GitHub (13.2), the kitchen printer that is
  offline (16.1), "who deleted that?" (17.5), a whole Region down (23.3).

Track 1 gets the café's menu page live on AWS with a budget watching the bill. Track 2 runs the
whole ordering app on AWS. Track 3 secures, automates, monitors and scales it.

---

## 4. Outline: 3 tracks, 24 chapters, 85 lessons

Kinds are the shell's guided kinds: Concept, How-to, Project, Fix it. "From" = the old bites whose
content moves into the new lesson: each of the 96 bites is used **exactly once**, so it becomes one
`alias` (checked with a script: the outline data is in the session scratchpad and becomes
`revamp/outline.json` at step 1). Where a new lesson is mostly one old bite, it may keep that bite's
slug so the old URL opens it directly (decided at step 1).

### Track 1: Foundations (beginner)
*From "what is the cloud" to the café's menu page live on AWS, with a budget watching the bill.*

#### 1. Cloud computing
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 1.1 | **Cloud computing** | Concept | The café's back-office server and what goes wrong (it dies at lunch, the holiday rush, buying hardware up front); renting computing over the internet; on-demand, pay-as-you-go, elasticity; CapEx vs. OpEx; why the cloud isn't automatically cheaper. | cloud-computing-essentials, capex-to-opex |
| 1.2 | **Cloud service models** | Concept | IaaS, PaaS and SaaS through one question: who looks after what? Serverless as the far end; where the café's ordering app could run. | iaas-paas-saas |
| 1.3 | **Cloud deployment models** | Concept | Public, private, hybrid and multicloud; when each makes sense; which one the café is choosing. | cloud-deployment-models |

#### 2. AWS
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 2.1 | **Amazon Web Services** | Concept | What AWS is (Regions of data centers, a global network, many services behind one API); the main service groups; the six advantages of cloud computing from AWS's own overview; everything is an API call. | *(new)* |
| 2.2 | **AWS accounts** | How-to | Signing up; the account as the boundary for resources, bills and access; the root user and why it stays locked away (MFA, no access keys); the free plan vs. the paid plan (credits, six months, what the free plan blocks, upgrading) and the legacy Free Tier for older accounts. | aws-account-and-root-user, aws-free-tier |
| 2.3 | **Administrative user** | How-to | An IAM user for yourself with console access, MFA and administrator rights through a group; signing in with the account's sign-in URL; why not root, and why not IAM Identity Center yet on a free-plan account (22.1). Only the steps here; chapter 4 explains users, groups and policies. | *(new)* |
| 2.4 | **The AWS Management Console and CloudShell** | How-to | A tour: the Region selector, search, Unified Settings, the service consoles, Billing and Cost Management; AWS CloudShell (a browser terminal that is already signed in); the mobile app in brief; when to click and when to script. | aws-management-console-and-cloudshell |
| 2.5 | **The AWS CLI** | How-to | Install AWS CLI v2 (or use CloudShell); `aws login` with your console sign-in, no access keys; profiles; the shape of a command (service, operation, options); `--region`, `--output table`, `--query`, `help`; line breaks in Bash vs. PowerShell. | aws-cli-fundamentals |

#### 3. Global infrastructure
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 3.1 | **Regions** | Concept | What a Region is; choosing one for the café (customers' distance, data rules, services offered, price); global vs. regional services (IAM, Route 53 and CloudFront vs. EC2, S3 data, RDS); Regions you must opt in to; the European Sovereign Cloud and GovCloud in brief. | choosing-an-aws-region, global-vs-regional-services |
| 3.2 | **Availability Zones** | Concept | Separate data centers inside a Region; AZ names vs. AZ IDs; why the café runs in two zones; what happens when one zone fails (stepped diagram); data transfer between zones. | regions-and-availability-zones |
| 3.3 | **Edge locations** | Concept | Points of presence for CloudFront and Route 53; Local Zones, Wavelength Zones and Outposts: AWS closer to users or inside your own building; which of them the café needs (one of them, later). | edge-locations-and-points-of-presence |

#### 4. Identity and access
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 4.1 | **Shared responsibility model** | Concept | Security *of* the cloud vs. security *in* the cloud; how the line moves from EC2 to RDS to Lambda to S3; shared controls (patching, configuration, training); compliance reports in AWS Artifact. | shared-responsibility-model, shared-responsibility-by-service, shared-controls-and-compliance |
| 4.2 | **IAM users and groups** | How-to | Principals; authentication vs. authorization; users, groups and the user from 2.3; a read-only group for the café's manager; why people should not get access keys; where IAM Identity Center fits. | iam-identities |
| 4.3 | **IAM policies** | Concept | A policy as JSON (Version, Statement, Effect, Action, Resource, Condition); AWS managed vs. customer managed vs. inline; identity-based vs. resource-based; how AWS decides: denied unless allowed, an explicit deny always wins. | iam-policies-and-json |
| 4.4 | **IAM roles** | Concept | Permissions without a person: a role, its trust policy and its permissions policy; temporary credentials from AWS STS; who assumes roles (EC2, Lambda, another account, GitHub); why roles replace stored keys. | iam-roles-and-sts |

#### 5. Costs
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 5.1 | **AWS pricing** | Concept | What decides the bill (time running, size, storage, requests, data leaving AWS, Region); free plan credits and always-free offers; estimating the café with the Pricing Calculator; AWS Support plans in brief (Developer and Business Support end on 1 January 2027). | aws-pricing-fundamentals |
| 5.2 | **Budgets and billing alerts** | How-to | Billing and Cost Management: Free Tier alerts, a monthly cost budget with e-mail alerts for the café, Cost Explorer by service and tag; a budget warns, it doesn't stop spending (budget actions in brief). | aws-budgets-and-billing-alarms, aws-cost-tools |
| 5.3 | **Project: the café's menu page on AWS** | Project | A tagged S3 bucket in the course Region, static website hosting, a bucket policy for public reads, upload `index.html`, open the page, look at its cost, delete the bucket. (Chapter 20 makes the bucket private again behind CloudFront.) | *(new)* |

### Track 2: Building on AWS (intermediate)
*Run the café's ordering app on AWS: compute, load balancing, serverless, storage, databases, networks, identity and secrets.*

#### 6. Amazon EC2
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 6.1 | **Compute options** | Concept | Where the café's API could run: EC2, Lambda (event and web functions), ECS and Fargate, EKS, Elastic Beanstalk, Lightsail (App Runner closed to new customers in 2026); a decision flow; the path this track takes. | compute-decision-matrix |
| 6.2 | **EC2 instances** | How-to | `aws ec2 run-instances` for the café API in the default VPC: the Amazon Linux 2023 image from its public SSM parameter (never a hard-coded AMI ID), a free-plan instance type that matches the image's architecture, a security group for port 80, user data that installs Node.js and starts the API; connecting with EC2 Instance Connect or SSH and a key pair (Session Manager in 12.2); terminate. | ec2-virtual-servers, amis-and-bootstrapping, ec2-key-pairs-and-connecting |
| 6.3 | **Instance types and EBS volumes** | Concept | Reading `t4g.micro` (family, generation, processor, size); the families; burstable credits; Graviton (Arm) vs. x86; EBS volume types, root vs. data volumes, snapshots and your own AMIs; instance store and what it loses. | ec2-instance-types, ebs-vs-instance-store, ebs-volume-types-and-snapshots |
| 6.4 | **EC2 costs** | Concept | On-Demand by the second; stopped vs. terminated (attached EBS volumes and Elastic IP addresses still cost money); public IPv4 addresses are charged by the hour; Spot Instances and the two-minute warning; Savings Plans and Reserved Instances in brief (22.2); Dedicated Hosts in one line. | ec2-pricing-models |

#### 7. Load balancing and Auto Scaling
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 7.1 | **Elastic Load Balancing** | Concept | Why one server is not enough at lunchtime; Application, Network and Gateway Load Balancers; listeners, target groups and health checks; spreading across zones. | elastic-load-balancing |
| 7.2 | **Application Load Balancers** | How-to | An ALB in front of two café instances in two zones: target group with `/health`, listener, the security-group chain (internet → ALB → instances), the ALB's DNS name. | target-groups-and-health-checks |
| 7.3 | **Auto Scaling groups** | How-to | A launch template from 6.2's settings; minimum, maximum and desired capacity across zones; replacing unhealthy instances; a target tracking policy for the lunch rush and a scheduled action for opening hours; instance refresh in brief. | auto-scaling-groups, asg-scaling-policies |
| 7.4 | **Unhealthy targets** | Fix it | The ALB returns 502 or 503 and every target is unhealthy: the wrong health-check path or port, a security group that doesn't let the ALB in, user data that failed, a grace period that is too short. | *(new)* |

#### 8. AWS Lambda
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 8.1 | **AWS Lambda** | Concept | Code that runs when something happens; functions, events and the execution environment (init, invoke, shutdown); event functions vs. web functions; paying per request and duration; the café's uses (nightly sales report, kitchen notices). | serverless-computing-principles, lambda-execution-and-lifecycle |
| 8.2 | **Lambda functions** | How-to | The nightly report as a Node.js 24 handler; an execution role (trust policy for Lambda, logging permissions); `aws lambda create-function`, `invoke`, logs in CloudWatch Logs; updating the code. | lambda-permissions-and-execution-roles |
| 8.3 | **Lambda triggers** | How-to | Synchronous, asynchronous and polling (event source mappings); a schedule from EventBridge Scheduler for the nightly run; the function's resource-based policy; S3 events, function URLs and API Gateway in brief. | lambda-triggers-and-invocations |
| 8.4 | **Memory, timeouts and concurrency** | Concept | Memory buys CPU; the timeout (default and maximum); `/tmp`; environment variables; cold starts; reserved and provisioned concurrency; SnapStart in one line. | lambda-configuration-and-limits, cold-starts-and-concurrency |
| 8.5 | **Lambda web functions** | How-to | The café API's own `node:http` server on Lambda without a handler: the endpoint variable, the HTTPS endpoint, revisions, several requests per environment; where web functions are available (decision 3). | *(new)* |

#### 9. Storage
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 9.1 | **Storage on AWS** | Concept | Block, file and object storage: EBS (recap), EFS, FSx, S3; moving data in (DataSync, Transfer Family, Storage Gateway, Snow devices) in brief; what the café stores where. | *(new)* |
| 9.2 | **S3 buckets and objects** | How-to | Bucket names and Regions, keys that look like folders, durability and strong consistency; `aws s3` (`mb`, `cp`, `ls`, `sync`) vs. `aws s3api`; the café's menu photos. | s3-buckets-and-objects, s3-durability-and-consistency, s3-basic-operations-cli |
| 9.3 | **Storage classes and lifecycle** | How-to | Standard, Intelligent-Tiering, Standard-IA, One Zone-IA, the Glacier classes and Express One Zone (storage price vs. retrieval, minimum days); a lifecycle rule that moves old receipts down and finally deletes them. | s3-storage-classes, s3-lifecycle-management |
| 9.4 | **Versioning and Object Lock** | How-to | Versioning and delete markers; getting a deleted photo back; Object Lock retention for receipts (governance vs. compliance mode); replication in brief. | s3-versioning-and-object-lock |
| 9.5 | **S3 access** | How-to | Private by default (Block Public Access, Object Ownership with ACLs disabled, default encryption); bucket policies vs. IAM policies; a presigned URL for one photo; CORS for the order page. | s3-security-and-block-public-access, s3-bucket-policies-and-cors |

#### 10. Relational databases
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 10.1 | **Databases on AWS** | Concept | Managed vs. running your own on EC2; relational vs. NoSQL; RDS engines, Aurora, DynamoDB, ElastiCache and the special-purpose databases in brief; what the café picks. | managed-databases-overview |
| 10.2 | **Amazon RDS for PostgreSQL** | How-to | A DB instance for the café's orders: instance class, storage, `--manage-master-user-password`, not publicly accessible, a security group that admits only the API; the API's connection settings and TLS. | amazon-rds-architecture |
| 10.3 | **RDS availability and backups** | Concept | Multi-AZ deployments and failover; read replicas (asynchronous, scaling reads, another Region); automated backups, point-in-time restore to a new instance, snapshots. | rds-multi-az-vs-read-replicas |
| 10.4 | **Amazon Aurora** | Concept | Aurora's shared storage across three zones; Aurora PostgreSQL-compatible; Serverless v2; Global Database and Aurora DSQL in brief; when the café would move. | amazon-aurora-storage |

#### 11. Amazon VPC
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 11.1 | **VPCs and subnets** | How-to | Address ranges in plain words (CIDR); the default VPC vs. the café's own (`10.0.0.0/16`); public and private subnets in two zones; the addresses AWS keeps in every subnet. | vpc-architecture-and-cidrs, subnets-public-and-private |
| 11.2 | **Route tables and gateways** | How-to | Route tables; the internet gateway (what makes a subnet public); a NAT gateway for private subnets and what it costs; egress-only gateways for IPv6 in brief. | internet-and-nat-gateways |
| 11.3 | **Security groups and network ACLs** | How-to | Stateful vs. stateless; security groups that reference each other (ALB → API → database); network ACL rule order and ephemeral ports; the café's three groups. | security-groups-vs-nacls |
| 11.4 | **Traffic that doesn't arrive** | Fix it | The API can't reach the database: the wrong security-group source, a network ACL, a missing route; Reachability Analyzer and VPC Flow Logs (`REJECT` records). | vpc-flow-logs-and-troubleshooting |
| 11.5 | **VPC endpoints and connections** | Concept | A gateway endpoint so private instances reach S3 without a NAT gateway; interface endpoints (PrivateLink); VPC peering and Transit Gateway; Site-to-Site VPN, Client VPN and Direct Connect for the café's shops. | vpc-peering-and-endpoints |

#### 12. Access for applications
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 12.1 | **Least privilege** | How-to | Narrowing the developers' and the API's policies: conditions, the full evaluation order (identity and resource policies, permissions boundaries, SCPs in brief); IAM Access Analyzer and last-accessed information. | iam-least-privilege |
| 12.2 | **Roles for EC2** | How-to | An instance profile for the café API; IMDSv2 and how the SDK finds credentials; the API reads menu photos from S3 with the AWS SDK for JavaScript v3 and no keys; Session Manager now works. | ec2-instance-profiles-and-metadata, aws-sdks-and-programmatic-access |
| 12.3 | **Access denied** | Fix it | `AccessDenied` and `UnauthorizedOperation`: reading the message (which policy type denied), no allow, an explicit deny, a bucket policy, the wrong role (`aws sts get-caller-identity`), `decode-authorization-message`. | *(new)* |

#### 13. Secrets and configuration
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 13.1 | **Secrets Manager and Parameter Store** | How-to | The database password RDS keeps in Secrets Manager; reading it from the API with the instance role; rotation; settings that aren't secret (`SHOP_NAME`) in Parameter Store; SecureString; when each fits. | secrets-manager-vs-parameter-store |
| 13.2 | **A leaked access key** | Fix it | An access key pushed to GitHub: what AWS does (notification, quarantine policy), what you do first (deactivate, then delete), checking CloudTrail for misuse, replacing keys with roles and `aws login`; secret scanning. | *(new)* |
| 13.3 | **Project: the café's ordering app on AWS** | Project | The café's VPC; the API in an Auto Scaling group behind an ALB with an instance role; RDS for PostgreSQL in private subnets with its password in Secrets Manager; menu photos in S3 through a gateway endpoint; the nightly report as a scheduled Lambda function; tags and a budget; delete it all at the end. | *(new)* |

### Track 3: AWS in production (advanced)
*Deep dives, picked as you need them: containers, NoSQL, messaging, monitoring, infrastructure as code, CI/CD, the edge, security, governance and reliability. Chapters 14–23 can be taken in any order (19 builds on 18); chapter 24 comes last.*

#### 14. Containers
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 14.1 | **Containers on AWS** | Concept | ECS vs. EKS; Fargate vs. EC2 capacity; ECS Express Mode; App Runner's status; Lightsail containers in one line; which fits the café image from the Docker course. | *(new)* |
| 14.2 | **Amazon ECR** | How-to | A private repository for the café image; signing Docker in with `aws ecr get-login-password`; pushing; lifecycle policies; basic and enhanced scanning. | containers-on-aws-and-ecr |
| 14.3 | **Amazon ECS and Fargate** | How-to | Cluster, task definition, service; the task execution role vs. the task role; the café API on Fargate behind an ALB; Express Mode as the short path. | amazon-ecs-and-fargate |
| 14.4 | **Amazon EKS** | Concept | What EKS runs for you (control plane) and what is yours (nodes, upgrades); managed node groups, Fargate and EKS Auto Mode; version support; links to the Kubernetes course. | amazon-eks-kubernetes |

#### 15. Amazon DynamoDB
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 15.1 | **Amazon DynamoDB** | Concept | Tables, items and attributes; partition and sort keys; on-demand vs. provisioned capacity; designing from access patterns; when the café uses DynamoDB (loyalty stamps) and when RDS. | amazon-dynamodb-essentials, choosing-rds-vs-dynamodb |
| 15.2 | **DynamoDB tables** | How-to | The loyalty table: `create-table`, `put-item`, `get-item`, `query`, a conditional write, a global secondary index, TTL; run for real against DynamoDB local. | *(new)* |

#### 16. Messaging and events
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 16.1 | **Loose coupling** | Concept | Why the order form shouldn't wait for the kitchen printer; queues, topics and event buses; the café's order flow (stepped diagram). | loosely-coupled-architectures |
| 16.2 | **Amazon SQS** | How-to | A queue for new orders: send, receive, delete; visibility timeout; a dead-letter queue; standard vs. FIFO; a Lambda function that reads the queue. | amazon-sqs-queues |
| 16.3 | **Amazon SNS** | How-to | A topic for "order placed": an e-mail subscription for the owner, fan-out to SQS, message filtering. | amazon-sns-pubsub |
| 16.4 | **Amazon EventBridge** | How-to | Event buses, rules and event patterns; AWS events (an instance stopped) and the café's own events; schedules (recap of 8.3); Pipes in brief. | amazon-eventbridge-event-bus |

#### 17. Monitoring
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 17.1 | **CloudWatch metrics** | How-to | Metrics, namespaces, dimensions and statistics; the ALB's and the database's metrics; a custom metric for orders; a dashboard. | cloudwatch-metrics-and-dashboards |
| 17.2 | **CloudWatch Logs** | How-to | Log groups and streams; retention (the default keeps logs forever); the CloudWatch agent on the café's instances; Logs Insights queries. | cloudwatch-logs-and-insights |
| 17.3 | **CloudWatch alarms** | How-to | Alarm states; thresholds that matter (5xx from the ALB, failed orders) instead of CPU spikes; SNS notifications; composite alarms; avoiding alert fatigue. | cloudwatch-alarms-and-notifications |
| 17.4 | **Tracing** | How-to | Following one order through the ALB, the API and the database; OpenTelemetry for Node.js and X-Ray; the X-Ray SDKs and daemon in maintenance mode since 25 February 2026 (security fixes only). | tracing-an-end-to-end-request |
| 17.5 | **AWS CloudTrail** | How-to | Who did what: event history, a trail to S3, finding who deleted a bucket; CloudTrail Lake and AWS Config in brief. | aws-cloudtrail-auditing |

#### 18. Infrastructure as code
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 18.1 | **Infrastructure as code** | Concept | Declarative files instead of clicks; idempotent deployments and drift; CloudFormation, the CDK, SAM and Terraform compared. | iac-principles-and-benefits, comparing-iac-tools |
| 18.2 | **CloudFormation templates** | How-to | Sections (only `Resources` is required), parameters, `!Ref`, `!GetAtt`, `!Sub`, outputs: the café's bucket and table in YAML; checking with cfn-lint. | cloudformation-templates |
| 18.3 | **CloudFormation stacks** | How-to | `aws cloudformation deploy`; change sets before every change; rollback; drift detection; `DeletionPolicy`; outputs and exports; nested stacks in brief. | cloudformation-stacks-and-changesets |
| 18.4 | **AWS CDK** | How-to | The same infrastructure in TypeScript: an app, stacks and constructs (L1, L2, patterns); `cdk synth` and the template it writes; `cdk diff`, `cdk deploy`, bootstrapping. | *(new)* |

#### 19. CI/CD
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 19.1 | **GitHub Actions and AWS** | How-to | Build, test, deploy on GitHub Actions or AWS CodePipeline; signing in without stored keys: an IAM OIDC identity provider, a role whose trust policy names the repository and branch, `permissions: id-token: write`, `aws-actions/configure-aws-credentials`. | *(new)* |
| 19.2 | **Deployment workflows** | How-to | A workflow that deploys the CloudFormation stack and then the café API; GitHub environments with required reviewers for production; links to the CI/CD Pipelines course. | *(new)* |

#### 20. DNS and content delivery
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 20.1 | **Amazon Route 53** | How-to | Hosted zones and records; alias records to an ALB or CloudFront; routing policies (simple, weighted, latency, failover, geolocation) and health checks; registering a domain (it costs money). | route-53-hosted-zones-and-records, route-53-routing-policies |
| 20.2 | **Amazon CloudFront** | How-to | A distribution in front of the café: the menu bucket made private again with origin access control, the ALB as a second origin, cache behaviours and TTLs, invalidations, HTTPS with an ACM certificate (issued in us-east-1). | cloudfront-cdn-and-caching, cloudfront-security-and-certificates |

#### 21. Security
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 21.1 | **Defense in depth** | Concept | Layers from the edge to the data, mapped to what the café already has; Zero Trust ideas in brief. | defense-in-depth-on-aws |
| 21.2 | **Encryption and AWS KMS** | Concept | Encryption at rest (S3 by default, EBS, RDS) and in transit (TLS); AWS managed vs. customer managed keys; envelope encryption; key policies. | aws-kms-and-envelope-encryption |
| 21.3 | **Threat detection and protection** | Concept | GuardDuty, Inspector, Security Hub, Macie and Detective in one table; AWS WAF on the ALB or CloudFront; Shield Standard vs. Shield Advanced. | security-services-guardduty-waf-shield |

#### 22. Governance and cost
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 22.1 | **AWS Organizations** | Concept | One account per environment; organizational units; service control and resource control policies; consolidated billing; Control Tower landing zones; IAM Identity Center for people (and why creating an organization ends the free plan). | *(new)* |
| 22.2 | **Cost optimization** | Concept | Cost Explorer and cost allocation tags; rightsizing with Compute Optimizer; Savings Plans vs. Reserved Instances; Spot for batch work; Trusted Advisor and Cost Optimization Hub; turning things off at night. | cost-optimization-levers |

#### 23. Reliability
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 23.1 | **High availability** | Concept | High availability vs. fault tolerance; the café's single points of failure and the Multi-AZ fix for each; what an AWS SLA promises. | ha-fault-tolerance-redundancy, multi-az-resilience-patterns |
| 23.2 | **Backups and recovery objectives** | How-to | RTO and RPO for the café; AWS Backup (backup plan, vault, rules, a copy in another Region); a restore drill. | rto-and-rpo-metrics |
| 23.3 | **Disaster recovery strategies** | Concept | Backup and restore, pilot light, warm standby, multi-site active/active: cost vs. recovery time; what a whole Region going down looks like (AWS's own post-event summaries). | disaster-recovery-strategies |

#### 24. Architecture
| # | Lesson | Kind | Content | From (old bites) |
|---|---|---|---|---|
| 24.1 | **AWS Well-Architected Framework** | Concept | The six pillars as questions to ask about the café; design principles; trade-offs between pillars; the Well-Architected Tool and lenses. | well-architected-framework-overview, the-six-pillars-of-architecture, architectural-trade-offs |
| 24.2 | **Cloud adoption and migration** | Concept | The AWS Cloud Adoption Framework's perspectives; migration strategies (the 7 Rs) for the café's old server; Application Migration Service and DMS in brief. | *(new)* |
| 24.3 | **Project: the café in production** | Project | The whole app from CloudFormation: VPC, ALB and Auto Scaling group, RDS Multi-AZ with Secrets Manager, S3 and CloudFront, alarms, a budget, a backup plan, and a GitHub workflow with OIDC; a Well-Architected review of the result. May be split in two when written (as Azure's was). | three-tier-web-architecture, verifying-against-the-six-pillars |

**Totals:**

| Track | Chapters | Lessons |
|---|---|---|
| 1. Foundations | 1–5 | 18 |
| 2. Building on AWS | 6–13 | 33 |
| 3. AWS in production | 14–24 | 34 |
| **Total** | **24** | **85** |

Kinds: 36 Concept, 42 How-to, 3 Project, 4 Fix it. About 10–11 hours of reading, more with the
hands-on parts.

**Sixteen lessons have no bite behind them** (the Azure course had three), because the old course
skipped things a beginner needs or the exam expects: *Amazon Web Services* (2.1), *Administrative
user* (2.3), the three projects (5.3, 13.3, 24.3), the Fix-its *Unhealthy targets* (7.4), *Access
denied* (12.3) and *A leaked access key* (13.2), *Lambda web functions* (8.5, decision 3), *Storage
on AWS* (9.1), *Containers on AWS* (14.1), *DynamoDB tables* (15.2), *AWS CDK* (18.4), the two CI/CD
lessons (19.1, 19.2), *AWS Organizations* (22.1) and *Cloud adoption and migration* (24.2). The
fourth Fix-it (11.4) comes from the network-troubleshooting bite; the two pitfall bites become the
root-user and Block Public Access parts of 2.2 and 9.5.

### 4.1 Old React lessons and where they go (`content/legacy.json`)

The course was a React app with 24 long lessons before the bites; `legacy.json` maps them to bites
today and is rewritten to map them to the new lessons. The first lesson listed is where the old URL
lands; old `/quiz` URLs go to that lesson's chapter. Bite URLs and bite progress follow the
`aliases`.

**One slug clash:** `shared-responsibility-model` is both an old React slug and a bite slug. The
shell refuses an alias that equals a legacy slug, so lesson 4.1 keeps that slug (the old React URL
and the bite URL both open it directly). Four other old React slugs (`databases-on-aws`,
`containers-on-aws`, `infrastructure-as-code`, `cost-optimization`) fit new lessons and may become
their slugs, as `containers-on-azure` did (decided at step 1).

| Old | Slug | → New |
|---|---|---|
| L1 | `what-is-aws-and-cloud` | 1.1, 1.2, 1.3, 2.1 |
| L2 | `aws-global-infrastructure` | 3.1, 3.2, 3.3 |
| L3 | `aws-accounts-and-free-tier` | 2.2, 2.3, 5.2 |
| L4 | `shared-responsibility-model` | 4.1 |
| L5 | `iam-fundamentals` | 4.2, 4.3, 4.4, 12.1 |
| L6 | `interacting-with-aws` | 2.4, 2.5, 12.2 |
| L7 | `ec2-fundamentals` | 6.2, 6.3 |
| L8 | `s3-fundamentals` | 9.2, 9.5 |
| L9 | `vpc-and-networking` | 11.1, 11.2, 11.3, 11.4, 11.5 |
| L10 | `ec2-in-depth` | 6.3, 6.4, 12.2 |
| L11 | `load-balancing-and-auto-scaling` | 7.1, 7.2, 7.3 |
| L12 | `s3-in-depth` | 9.3, 9.4, 9.5 |
| L13 | `databases-on-aws` | 10.1, 10.2, 10.3, 10.4, 15.1 |
| L14 | `lambda-and-serverless` | 8.1, 8.2, 8.3, 8.4 |
| L15 | `monitoring-with-cloudwatch` | 17.1, 17.2, 17.3, 17.5 |
| L16 | `infrastructure-as-code` | 18.1, 18.2, 18.3 |
| L17 | `dns-and-content-delivery` | 20.1, 20.2 |
| L18 | `decoupling-with-messaging` | 16.1, 16.2, 16.3, 16.4 |
| L19 | `high-availability-and-dr` | 23.1, 23.2, 23.3 |
| L20 | `security-in-depth` | 21.1, 21.2, 21.3, 13.1 |
| L21 | `well-architected-framework` | 24.1 |
| L22 | `cost-optimization` | 22.2, 5.1, 5.2 |
| L23 | `containers-on-aws` | 14.1, 14.2, 14.3, 14.4, 6.1 |
| L24 | `capstone-well-architected-web-app` | 24.3, 24.1, 17.4 |

---

## 5. How facts and code are checked (the "no-hallucination" contract)

**Sources:** primary ones only: docs.aws.amazon.com (service user guides, the AWS CLI command
reference, the CloudFormation resource reference, the Lambda runtimes page, IAM, Billing), AWS
whitepapers (Overview of Amazon Web Services, Well-Architected Framework, Cloud Adoption
Framework, disaster recovery), the AWS Certified Cloud Practitioner exam guide, aws.amazon.com only
for the Free Tier and plan terms, What's New posts, the service-level agreements and post-event
summaries, the GitHub repositories of aws/aws-cli, aws-cloudformation/cfn-lint, aws/aws-cdk and
the `aws-actions/*` actions (their `action.yml`), nodejs.org and postgresql.org for supported
versions. A claim that cannot be checked is left out.

**Found today (2026-12-03) through searches limited to AWS's own sites; each is re-read on its page
at step 0 before a lesson relies on it:**

| Fact | Where |
|---|---|
| Accounts created on or after 15 July 2025: USD 100 in credits at sign-up and up to USD 100 more for completing activities; a **free plan** that ends after 6 months or when the credits run out (whichever comes first) and doesn't offer services that could use up the credits; a **paid plan** with full access that still uses the credits. Older accounts keep the legacy 12-month Free Tier; always-free offers exist in both. (The terms page and the FAQ disagree on when credits expire: 6 or 12 months; settled at step 0.) | aws.amazon.com/free, Billing docs "Choosing a plan", What's New 2025-07 |
| **Creating an AWS organization moves a free-plan account to the paid plan**; IAM Identity Center's recommended organization instance needs one (an account instance only covers applications, not AWS account access). This is why decision 2 recommends an IAM user for the learner's own sign-in. | IAM Identity Center docs, "Enable IAM Identity Center" |
| `aws login` (AWS CLI **2.32.0** or later, November 2025): temporary CLI credentials from your console sign-in (root, IAM user or federated); IAM users need the `SignInLocalDevelopmentAccess` permissions; sessions up to 12 hours; `aws logout`. IAM Identity Center users use `aws sso login`. The CLI reference is at **2.42.x** today. | AWS CLI user guide "Login for AWS local development", CLI reference |
| EC2 instance types covered by the free plan: `t3.micro`, `t3.small`, `t4g.micro`, `t4g.small`, `t8i.micro`, `t8i.small`, `t9g.micro`, `t9g.small`, `c7i-flex.large`, `m7i-flex.large` (step 0; older accounts: `t2.micro`, `t3.micro`); `aws ec2 describe-instance-types` with the `free-tier-eligible` filter lists them; the separate `t4g.small` trial ends 31 December 2026. | EC2 user guide "Track your Free Tier usage" |
| **Amazon Linux 2 reached end of support on 30 June 2026**; Amazon Linux 2023 is supported until June 2029. | Amazon Linux 2 FAQs |
| Lambda runtimes: `nodejs24.x` deprecated 30 April 2028, `python3.14` 30 June 2029; `nodejs20.x` deprecated 30 April 2026 (creating functions blocked from 29 July 2027). | Lambda developer guide "Lambda runtimes" |
| **Lambda web functions** (launched 12 October 2026): a normal Node.js HTTP server runs on Lambda without a handler; it listens on the address in `AWS_LAMBDA_HTTP_ENDPOINT`; endpoints are HTTPS-only on port 443; several requests per execution environment (default 64, range 1–128); request timeout 30 s by default, up to 900 s; runtimes `nodejs24.x` and `nodejs26.x`, `python3.15` in preview. Launch Regions (us-east-1, us-east-2, us-west-2, ap-northeast-1, eu-west-1) come from secondary sources only: confirmed on AWS's pages at step 0. | Lambda developer guide "Web Function runtimes", AWS Compute blog |
| **AWS App Runner is no longer open to new customers** (since 30 April 2026); existing services keep running; AWS points new customers to **Amazon ECS Express Mode** (November 2025: an image plus two roles gives a Fargate service behind an ALB). | App Runner "availability change", What's New 2025-11 |
| **X-Ray SDKs and daemon:** **maintenance mode since 25 February 2026** (security fixes only; the timeline page gives no end date, corrected at step 0); AWS recommends OpenTelemetry and the CloudWatch agent or the OpenTelemetry Collector. | X-Ray developer guide "SDK and daemon end of support timeline" |
| **AWS Support:** Developer and Business Support closed to new subscriptions on 2 December 2025 and end on **1 January 2027**; the plans are Basic, Business Support+, Enterprise Support and Unified Operations. | AWS Support user guide "AWS Support plans" |
| Cloud Practitioner exam **CLF-C02**: Cloud Concepts 24 %, Security and Compliance 30 %, Cloud Technology and Services 34 %, Billing, Pricing, and Support 12 %; the in-scope service list is "non-exhaustive and subject to change" (current revision date confirmed at step 0). | CLF-C02 exam guide |
| **DynamoDB local 3.3.2** (15 October 2026) needs Java 17 or newer (Java 21 is installed here). | DynamoDB developer guide "Release history for DynamoDB local" |
| `aws-actions/configure-aws-credentials`: the README shows **v6.3.x** (exact latest tag at step 0); OIDC needs `permissions: id-token: write` and `role-to-assume`. | the action's README and `action.yml` |

**To check at step 0:** how to run AWS CLI v2 on Windows without admin rights; the public SSM
parameters for Amazon Linux 2023 images (`resolve:ssm:` in `run-instances`) and which Node.js
versions AL2023's repositories offer; what the free plan blocks (load balancers, NAT gateways,
Multi-AZ, Organizations…) so each lesson can say so; the free-plan RDS instance classes and the
PostgreSQL versions RDS offers; the public IPv4 address charge and what a stopped instance keeps
paying for; S3 defaults (Block Public Access, ACLs disabled, SSE-S3) and the static website
endpoint; `create-bucket` outside `us-east-1`; the NAT gateway options (zonal and regional);
default VPC behaviour and VPC Block Public Access; IMDSv2 defaults; EC2 Instance Connect and
Session Manager on AL2023; the web functions CLI and Regions; ECS Express Mode's CLI; EKS versions
and Auto Mode; EventBridge Scheduler; DynamoDB's default capacity mode; CloudWatch Logs default
retention; OpenTelemetry for Node.js on AWS (ADOT, Application Signals); CloudFormation, cfn-lint
and CDK versions; the access-key exposure notification and quarantine policy; service and resource
control policies; Control Tower's current setup; AWS Backup; data transfer charges between zones;
the AWS SLA pages; post-event summaries for 23.3; Snow devices' availability; the AWS European
Sovereign Cloud's status; the CLF-C02 task statements item by item (for the README coverage table).

**What this machine has:** Node 24.22, Python 3.11.9, Java (JDK 21), Windows PowerShell 5.1. No
AWS CLI, SAM CLI, CDK, cfn-lint, Docker or PowerShell 7, and no AWS account signed in. So nothing
can be created in AWS without you (decision 1).

**How lessons are checked** (assuming decision 1 = (b), the recommendation):

- **Every `aws` command and option** is checked against `aws <command> help` of AWS CLI v2
  installed in the scratchpad (no sign-in needed) and its reference page. Each command is also run
  with dummy credentials against an address where nothing listens: the CLI validates option names
  and parameter types itself before it sends anything, so a command that reaches the network step
  is well formed. `--generate-cli-skeleton output` (the CLI's own service model) gives the exact
  shape of each response. Output of commands that talk to AWS follows the docs' examples and that
  shape with the café's names, introduced as "something like this", with the values that differ
  named (IDs, IP addresses, times). No invented output.
- **Every CloudFormation template passes cfn-lint** (AWS's open-source template linter, which
  checks resource types, property names and values against AWS's resource specifications); the CDK
  app in 18.4 is synthesized with `cdk synth`, so the template it shows is real. Change-set and
  deployment output come from the docs.
- **DynamoDB runs for real** against DynamoDB local (AWS's own downloadable version): the commands
  and the Node.js code in 15.2 show real output. What it doesn't do (capacity, global tables)
  comes from the docs.
- **The café's own code runs locally with Node 24:** the API against PostgreSQL 18 (embedded, as
  in the Azure course); Lambda handlers called with the sample events from the Lambda docs; the web
  function (8.5) as a local HTTP server listening on the endpoint variable. Code that needs a real
  AWS sign-in (the SDK reading S3 and Secrets Manager) is type-checked against the AWS SDK for
  JavaScript v3's own type definitions and checked against the SDK docs.
- **GitHub workflows** are checked against SchemaStore's workflow schema and each action's
  `action.yml`, as in the Docker and Azure courses.
- **No local check exists** for IAM policy validation (IAM Access Analyzer), CloudWatch Logs
  Insights queries and CloudFront behaviour: these follow the docs' own examples, adapted only in
  names.
- **Behaviour claims** (what a stopped instance still costs, which steps the free plan blocks, how
  long a Multi-AZ failover takes, what an ALB returns when no target is healthy) need a sentence on
  docs.aws.amazon.com that says so; SLA numbers and limits are quoted with their page and date, or
  left out.
- **Quiz:** the 156 old questions are a starting pool only; each kept question is checked against
  the new lesson text.
- Each lesson passes `npm run validate -- ../aws-revamp --strict` (from `course-shell`) and every
  page is checked at 375 px width in light and dark mode, from a private detached course-shell
  worktree (`course-shell-aws`, because other revamps share `course-shell`), launch entry
  `aws-revamp-dev` on port **4214** (free today).

---

## 6. Steps (⏸ = stop for your review)

| Step | What | Result |
|---|---|---|
| 0 | Worktree `aws-revamp`, branch `revamp/topics` from `origin/main` (`9385854`); move this plan into it. Lab per decision 1 (downloads checked against their published checksums or signatures); the step-0 facts in §5; private course-shell worktree + launch entry. | Clean working copy, lab ready |
| 1 ⏸ | `course.json` → `format: "guided"`, tracks, kinds, keep the brand (`#b45f00` with its current scale; portal colour `#FF9900`), `codeLanguages` bash, powershell, json, yaml, javascript, typescript, ini, sql, docker, html; `revamp/outline.json` + `revamp/build.py` (from the Azure revamp) → `content/topics.json`, `content/legacy.json`, `revamp/OUTLINE.md` (plus quiz and glossary from `revamp/quiz/`, `revamp/glossary/`); old bites removed (they stay in git history, titles in `revamp/old/bites.json`), the 156 old questions kept in `revamp/old/`. | You approve the outline |
| 2 ⏸ | Write **2 sample lessons**: 4.3 *IAM policies* (the hardest beginner concept: plain words for JSON, the evaluation order as a stepped diagram, myth/fact) and 6.2 *EC2 instances* (a how-to with the café API: the SSM image parameter, user data, every command checked against the CLI, docs-based output, clean-up). | You approve tone, length, visuals, code |
| 3 | Write Track 1 (chapters 1–5) with quiz and glossary per chapter; commit per chapter. | 18 lessons |
| 4 ⏸ | Short check-in after Track 1. | Feedback applied |
| 5 | Write Track 2 (chapters 6–13), then Track 3 (chapters 14–24); commit per chapter. | 67 more lessons |
| 6 | Quiz pass, glossary, home copy in `course.json` (badge, headline without "five-minute bites", featured lesson, a featured snippet of café code instead of the hard-coded AMI, quiz preview), README (with a CLF-C02 coverage table if decision 7 says so), and a guided authoring prompt in `prompts/` with a "where volatile facts live" table (replacing the bites-era prompt). | `validate --strict` passes |
| 7 ⏸ | Full check: every page at 375 px; all 96 bite URLs and all 24 old React URLs (and their `/quiz` URLs) redirect; bite progress and old React progress carried over. | Ready to publish |
| 8 ⏸ | Publish: check the default branch and the `github-pages` environment's branch policy; push to `origin/main`; check the live site; portal card (85 lessons, hours, description; through a temporary worktree of the portal repo, because the root `index.html` is deleted in the local working copy); fast-forward the local `aws/` checkout; remove the launch entry, the private shell worktree and the lab. | Live |

**Dependencies:** none blocking. The Docker, Kubernetes and CI/CD Pipelines courses that lessons
link to are live. Shell `main` (`af8112b`) already has everything the Azure revamp used: guided
format, tracks, glossary, aliases, legacy redirects and progress import, stepped diagrams, file
tabs (including `Dockerfile`), myth/fact quotes; Prism languages come from `codeLanguages`.

---

## 7. Decisions for you

1. **How lessons are checked** (the big one).
   (a) **You give me an AWS account to work in** (a free-plan account is enough for most of it):
   you sign in once in this session (`! aws login`); I create resources only with `cafe-` names
   and `Project=cafe` tags in one Region, under a budget alert, and delete them at the end of each
   chapter. Every command then shows real output. Costs come out of the credits; services that are
   expensive, slow or that would end the free plan (Organizations, Control Tower, Direct Connect,
   Transit Gateway, Shield Advanced, EKS clusters, Aurora Global Database) stay docs-only either
   way.
   (b) **Recommended: local lab + docs**, nothing for you to install or pay. I download into the
   scratchpad, each checked against its published checksum or signature: AWS CLI v2, cfn-lint and
   the AWS CDK, DynamoDB local, and the AWS SDK for JavaScript v3 for type checks. Commands are
   checked against the real CLI's help and its own parameter validation, templates lint clean,
   DynamoDB and all café code run for real, everything else follows the docs (§5). Can switch to
   (a) later and replace "something like this" output with real output.
   Optional add-on to (b): **moto**, an open-source AWS emulator that is *not* made by AWS, only to
   capture the CLI's own formatting of `aws s3` and SQS/SNS output; anything it returns would be
   shown as "something like this" and never used as evidence of how AWS behaves. Recommended: no.
   (c) Docs only (what the Docker course did).
2. **Your everyday sign-in** (lessons 2.3 and 2.5): an **IAM user** with a console password, MFA and
   administrator rights through a group, using `aws login` for the CLI, with no access keys
   anywhere (recommended: works on the free plan; IAM Identity Center is taught in 22.1 with
   Organizations), or **IAM Identity Center from day one** (AWS's preferred way for people, but it
   needs an organization, and creating one moves a free-plan account to the paid plan).
3. **Where the API runs in the Track 2 project:** **EC2 instances behind an Application Load
   Balancer in an Auto Scaling group** (recommended: the classic AWS setup that VPCs, security
   groups, roles and health checks are built around, and what the Cloud Practitioner and Solutions
   Architect exams assume), **Lambda web functions** (the same Node.js server with no servers to
   manage and HTTPS out of the box, but launched on 12 October 2026 and only in some Regions), or
   **ECS Express Mode** with the café's image from the Docker course (then the project moves after
   chapter 14). Either way, keep lesson 8.5 on web functions (recommended) or drop it (84
   lessons).
4. **Region:** `eu-west-1` (Ireland; recommended: in Europe like the Azure course's West Europe,
   and one of the Regions where web functions launched; checked at step 0 for every service the
   course uses), `us-east-1` (N. Virginia, where AWS launches most things first and where
   CloudFront certificates live anyway), or another.
5. **The café's database:** **RDS for PostgreSQL** as the hands-on database (recommended: the café
   already uses PostgreSQL in the Docker, Kubernetes and Azure courses; free-plan classes exist),
   with Aurora as a concept lesson (10.4); or **Aurora PostgreSQL Serverless v2** hands-on.
6. **Outline size:** 24 chapters / 85 lessons as above (recommended), or about 72 by folding 1.3
   into 1.2, 2.3 into 2.2, 3.3 into 3.1, 6.4 into 6.3, 7.1 into 7.2, 8.4 into 8.1, 9.4 into 9.3,
   10.4 into 10.1, 16.1 into 16.2, 17.5 into 17.2, 21.1 into 21.3, 23.1 into 23.3 and 24.2 into
   24.1 (longer, broader lessons).
7. **Cloud Practitioner (CLF-C02):** cover every task statement of the current exam guide at least
   briefly and add a table in the README mapping each to its lesson (recommended: the course is
   "fundamentals + hands-on", and the AZ-900 table worked for Azure), or don't track the exam.
8. **Code and commands:** **Node.js** for all code (the café's API, Lambda functions, SDK v3) with
   JSON for policies, YAML for CloudFormation and TypeScript for the CDK, and **Bash** for commands
   (CloudShell is Bash) with one note on PowerShell line breaks in 2.5 (recommended); or keep
   **Python** (boto3) for Lambda and SDK code as the old bites did.
9. **Running example:** Corner Café continued (recommended), or something else?
