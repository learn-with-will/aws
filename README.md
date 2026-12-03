# AWS Learn

A self-paced, content-only course on Amazon Web Services, built on the shared
[course-shell](https://github.com/learn-with-will/course-shell) in its **guided** format: three
tracks, 24 chapters and 86 lessons in a fixed order, from "what is the cloud?" to a Multi-AZ,
monitored production app deployed from CloudFormation by GitHub Actions. One running example,
Corner Café's ordering app (a menu page, a Node.js API, PostgreSQL and a nightly report), moves to
AWS and grows through the course. Commands are checked against **AWS CLI 2.43.2** and templates
against **cfn-lint 1.61.0**.

**Live:** <https://learn-with-will.github.io/aws/>

## Tracks

| Track | Chapters | Lessons |
|---|---|---|
| Foundations (beginner) | 1–5: cloud computing, AWS, global infrastructure, identity and access, costs | 18 |
| Building on AWS (intermediate) | 6–13: EC2, load balancing and Auto Scaling, Lambda, storage, databases, VPC, access for applications, secrets | 33 |
| AWS in production (advanced) | 14–24: containers, DynamoDB, messaging, monitoring, IaC, CI/CD, DNS and CDN, security, governance, reliability, architecture | 35 |

Each track ends with a project: the café's menu page as an S3 static website (5.3), the ordering
app on EC2 behind a load balancer with RDS for PostgreSQL, Secrets Manager and an instance role
(13.3), and production from nested CloudFormation stacks through a GitHub workflow (24.3 and 24.4).

## CLF-C02 coverage

The course isn't an exam-prep course, but every task statement of the
[AWS Certified Cloud Practitioner (CLF-C02) exam guide](https://docs.aws.amazon.com/aws-certification/latest/examguides/cloud-practitioner-02.html)
is covered at least briefly (guide checked on 3 December 2026):

| CLF-C02 task statement | Lessons |
|---|---|
| 1.1 Benefits of the AWS Cloud | 1.1, 2.1, 3.2, 7.3 |
| 1.2 Design principles of the AWS Cloud | 24.1 |
| 1.3 Benefits of and strategies for migration | 24.2 |
| 1.4 Cloud economics | 1.1, 5.1, 22.2 |
| 2.1 The shared responsibility model | 4.1 |
| 2.2 Security, governance and compliance concepts | 4.1, 17.5, 21.2, 22.1 |
| 2.3 Access management capabilities | 2.2–2.3, 4.2–4.4, 12.1, 22.1 |
| 2.4 Components and resources for security | 11.3, 13.1, 21.1, 21.3 |
| 3.1 Methods of deploying and operating | 1.3, 2.4–2.5, 12.2, 18.1, 11.5 |
| 3.2 The AWS global infrastructure | 3.1–3.3, 23.1, 23.3 |
| 3.3 Compute services | 6.1, 6.3, 7.1–7.3, 8.1, 14.1 |
| 3.4 Database services | 10.1–10.4, 15.1, 24.2 |
| 3.5 Network services | 11.1–11.5, 20.1–20.2 |
| 3.6 Storage services | 6.3, 9.1–9.5, 23.2 |
| 3.7 AI/ML and analytics services | 2.1 |
| 3.8 Other in-scope service categories | 2.1, 5.1, 16.1–16.4, 17.4, 19.1 |
| 4.1 Pricing models | 5.1, 6.4, 9.3, 22.2 |
| 4.2 Billing, budget and cost management | 5.1–5.2, 22.1–22.2 |
| 4.3 Technical resources and AWS Support options | 5.1, 22.2 |

## Course layout

```text
course.json                    course metadata, tracks, lesson kinds, brand, home page copy
content/topics.json            the 24 chapters, in order, with their lessons (generated)
content/lessons/*.md           one lesson per file
content/legacy.json            old lesson URLs (the 24-lesson React app) → the new lessons (generated)
content/glossary.json          terms and where each is defined (generated)
quiz/questions.json            practice questions (generated)
revamp/                        outline.json, build.py, quiz and glossary sources, the revamp plan
prompts/                       the authoring contract for this course
```

The 96 short lessons ("bites") of the previous version are listed as `aliases` in the new lessons,
so their URLs and learners' progress carry over.

## Working on the course

```bash
git clone https://github.com/learn-with-will/course-shell.git ../course-shell
cd ../course-shell
npm ci
npm run dev -- ../aws                  # live preview
npm run validate -- ../aws --strict    # the check the deploy runs
```

After editing `revamp/outline.json`, `revamp/quiz/*.json` or `revamp/glossary/*.json`, run
`python revamp/build.py` in this folder to regenerate the generated files.

## Accuracy

Every `aws` command is checked against the help of AWS CLI 2.43.2 (exact option names, since the
CLI also accepts abbreviations) and run against an unreachable endpoint, so the CLI's own parameter
checks pass before any network call. Every CloudFormation template passes cfn-lint, the CDK app
synthesizes, and the café's Node.js code runs locally. Facts come from the AWS documentation and
the GitHub documentation. Example output is shown only where it was produced locally or appears in
the documentation, and the course quotes no prices. See `prompts/aws-authoring-prompt.md`.
