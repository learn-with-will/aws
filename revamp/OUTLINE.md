# AWS course outline

Generated from `revamp/outline.json` by `revamp/build.py`. Status: ⬜ to write, ✅ written and checked.
"Old bites" become `aliases` (old URLs and progress move to the new lesson); "Old lessons" are the React-era lessons in `legacy.json`.

## Track: Foundations (beginner)

_From "what is the cloud" to the café's menu page live on AWS, with a budget watching the bill._

### 1. Cloud computing

_What the cloud is, the ways to use it, and why a small business would._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 1.1 | **Cloud computing** | `cloud-computing` | Concept | The café's back-office server and what goes wrong (it dies at lunch, the holiday rush, buying hardware up front); renting computing over the internet; on-demand, pay-as-you-go, elasticity; CapEx vs. OpEx; why the cloud isn't automatically cheaper. | `cloud-computing-essentials`, `capex-to-opex` | L1 | ✅ |
| 1.2 | **Cloud service models** | `cloud-service-models` | Concept | IaaS, PaaS and SaaS through one question: who looks after what? Serverless as the far end; where the café's ordering app could run. | `iaas-paas-saas` | L1 | ✅ |
| 1.3 | **Cloud deployment models** | `cloud-deployment-models` | Concept | Public, private, hybrid and multicloud; when each makes sense; which one the café is choosing. | `cloud-deployment-models` | L1 | ✅ |

### 2. AWS

_What AWS is, your own account, a safe everyday sign-in, the console and the CLI._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 2.1 | **Amazon Web Services** | `amazon-web-services` | Concept | What AWS is (Regions of data centers, a global network, many services behind one API); the main service groups; the six advantages of cloud computing from AWS's own overview; everything is an API call. | *(new)* | L1 | ✅ |
| 2.2 | **AWS accounts** | `aws-accounts` | How-to | Signing up; the account as the boundary for resources, bills and access; the root user and why it stays locked away (MFA, no access keys); the free plan vs. the paid plan (credits, six months, what the free plan blocks, upgrading) and the legacy Free Tier for older accounts. | `aws-account-and-root-user`, `aws-free-tier` | L3 | ✅ |
| 2.3 | **Administrative user** | `administrative-user` | How-to | An IAM user for yourself with console access, MFA and administrator rights through a group; signing in with the account's sign-in URL; why not root, and why not IAM Identity Center yet on a free-plan account (22.1). Only the steps here; chapter 4 explains users, groups and policies. | *(new)* | L3 | ✅ |
| 2.4 | **The AWS Management Console and CloudShell** | `aws-management-console` | How-to | A tour: the Region selector, search, Unified Settings, the service consoles, Billing and Cost Management; AWS CloudShell (a browser terminal that is already signed in); the mobile app in brief; when to click and when to script. | `aws-management-console-and-cloudshell` | L6 | ✅ |
| 2.5 | **The AWS CLI** | `aws-cli` | How-to | Install AWS CLI v2 (or use CloudShell); `aws login` with your console sign-in, no access keys; profiles; the shape of a command (service, operation, options); `--region`, `--output table`, `--query`, `help`; line breaks in Bash vs. PowerShell. | `aws-cli-fundamentals` | L6 | ✅ |

### 3. Global infrastructure

_Regions, Availability Zones and edge locations: where your resources actually run._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 3.1 | **Regions** | `regions` | Concept | What a Region is; choosing one for the café (customers' distance, data rules, services offered, price); global vs. regional services (IAM, Route 53 and CloudFront vs. EC2, S3 data, RDS); Regions you must opt in to; the European Sovereign Cloud and GovCloud in brief. | `choosing-an-aws-region`, `global-vs-regional-services` | L2 | ✅ |
| 3.2 | **Availability Zones** | `availability-zones` | Concept | Separate data centers inside a Region; AZ names vs. AZ IDs; why the café runs in two zones; what happens when one zone fails (stepped diagram); data transfer between zones. | `regions-and-availability-zones` | L2 | ✅ |
| 3.3 | **Edge locations** | `edge-locations` | Concept | Points of presence for CloudFront and Route 53; Local Zones, Wavelength Zones and Outposts: AWS closer to users or inside your own building; which of them the café needs (one of them, later). | `edge-locations-and-points-of-presence` | L2 | ✅ |

### 4. Identity and access

_Who looks after what, and how AWS decides who may do what: users, groups, policies and roles._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 4.1 | **Shared responsibility model** | `shared-responsibility-model` | Concept | Security *of* the cloud vs. security *in* the cloud; how the line moves from EC2 to RDS to Lambda to S3; shared controls (patching, configuration, training); compliance reports in AWS Artifact. | `shared-responsibility-model`, `shared-responsibility-by-service`, `shared-controls-and-compliance` | L4 | ✅ |
| 4.2 | **IAM users and groups** | `iam-users-and-groups` | How-to | Principals; authentication vs. authorization; users, groups and the user from 2.3; a read-only group for the café's manager; why people should not get access keys; where IAM Identity Center fits. | `iam-identities` | L5 | ✅ |
| 4.3 | **IAM policies** | `iam-policies` | Concept | A policy as JSON (Version, Statement, Effect, Action, Resource, Condition); AWS managed vs. customer managed vs. inline; identity-based vs. resource-based; how AWS decides: denied unless allowed, an explicit deny always wins. | `iam-policies-and-json` | L5 | ✅ |
| 4.4 | **IAM roles** | `iam-roles` | Concept | Permissions without a person: a role, its trust policy and its permissions policy; temporary credentials from AWS STS; who assumes roles (EC2, Lambda, another account, GitHub); why roles replace stored keys. | `iam-roles-and-sts` | L5 | ✅ |

### 5. Costs

_What makes the bill, a budget that warns you, and the café's first page on AWS._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 5.1 | **AWS pricing** | `aws-pricing` | Concept | What decides the bill (time running, size, storage, requests, data leaving AWS, Region); free plan credits and always-free offers; estimating the café with the Pricing Calculator; AWS Support plans in brief (Developer and Business Support end on 1 January 2027). | `aws-pricing-fundamentals` | L22 | ✅ |
| 5.2 | **Budgets and billing alerts** | `budgets-and-billing-alerts` | How-to | Billing and Cost Management: Free Tier alerts, a monthly cost budget with e-mail alerts for the café, Cost Explorer by service and tag; a budget warns, it doesn't stop spending (budget actions in brief). | `aws-budgets-and-billing-alarms`, `aws-cost-tools` | L3, L22 | ✅ |
| 5.3 | **Project: the café's menu page on AWS** | `project-menu-page` | Project | A tagged S3 bucket in the course Region, static website hosting, a bucket policy for public reads, upload `index.html`, open the page, look at its cost, delete the bucket. (Chapter 20 makes the bucket private again behind CloudFront.) | *(new)* |  | ✅ |

## Track: Building on AWS (intermediate)

_Run the café's ordering app on AWS: compute, load balancing, serverless, storage, databases, networks, identity and secrets._

### 6. Amazon EC2

_Virtual servers: launching one for the café, choosing its size and disks, and what it costs._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 6.1 | **Compute options** | `compute-options` | Concept | Where the café's API could run: EC2, Lambda (event and web functions), ECS and Fargate, EKS, Elastic Beanstalk, Lightsail (App Runner closed to new customers in 2026); a decision flow; the path this track takes. | `compute-decision-matrix` | L23 | ✅ |
| 6.2 | **EC2 instances** | `ec2-instances` | How-to | `aws ec2 run-instances` for the café API in the default VPC: the Amazon Linux 2023 image from its public SSM parameter (never a hard-coded AMI ID), a free-plan instance type that matches the image's architecture, a security group for port 80, user data that installs Node.js and starts the API; connecting with EC2 Instance Connect or SSH and a key pair (Session Manager in 12.2); terminate. | `ec2-virtual-servers`, `amis-and-bootstrapping`, `ec2-key-pairs-and-connecting` | L7 | ✅ |
| 6.3 | **Instance types and EBS volumes** | `instance-types-and-ebs-volumes` | Concept | Reading `t4g.micro` (family, generation, processor, size); the families; burstable credits; Graviton (Arm) vs. x86; EBS volume types, root vs. data volumes, snapshots and your own AMIs; instance store and what it loses. | `ec2-instance-types`, `ebs-vs-instance-store`, `ebs-volume-types-and-snapshots` | L7, L10 | ✅ |
| 6.4 | **EC2 costs** | `ec2-costs` | Concept | On-Demand by the second; stopped vs. terminated (attached EBS volumes and Elastic IP addresses still cost money); public IPv4 addresses are charged by the hour; Spot Instances and the two-minute warning; Savings Plans and Reserved Instances in brief (22.2); Dedicated Hosts in one line. | `ec2-pricing-models` | L10 | ✅ |

### 7. Load balancing and Auto Scaling

_More than one server: a load balancer in front, Auto Scaling behind, and health checks between._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 7.1 | **Elastic Load Balancing** | `elastic-load-balancing` | Concept | Why one server is not enough at lunchtime; Application, Network and Gateway Load Balancers; listeners, target groups and health checks; spreading across zones. | `elastic-load-balancing` | L11 | ✅ |
| 7.2 | **Application Load Balancers** | `application-load-balancers` | How-to | An ALB in front of two café instances in two zones: target group with `/health`, listener, the security-group chain (internet → ALB → instances), the ALB's DNS name. | `target-groups-and-health-checks` | L11 | ✅ |
| 7.3 | **Auto Scaling groups** | `auto-scaling-groups` | How-to | A launch template from 6.2's settings; minimum, maximum and desired capacity across zones; replacing unhealthy instances; a target tracking policy for the lunch rush and a scheduled action for opening hours; instance refresh in brief. | `auto-scaling-groups`, `asg-scaling-policies` | L11 | ✅ |
| 7.4 | **Unhealthy targets** | `unhealthy-targets` | Fix it | The ALB returns 502 or 503 and every target is unhealthy: the wrong health-check path or port, a security group that doesn't let the ALB in, user data that failed, a grace period that is too short. | *(new)* |  | ✅ |

### 8. AWS Lambda

_Code that runs when something happens, without servers to manage._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 8.1 | **AWS Lambda** | `aws-lambda` | Concept | Code that runs when something happens; functions, events and the execution environment (init, invoke, shutdown); event functions vs. web functions; paying per request and duration; the café's uses (nightly sales report, kitchen notices). | `serverless-computing-principles`, `lambda-execution-and-lifecycle` | L14 | ✅ |
| 8.2 | **Lambda functions** | `lambda-functions` | How-to | The nightly report as a Node.js 24 handler; an execution role (trust policy for Lambda, logging permissions); `aws lambda create-function`, `invoke`, logs in CloudWatch Logs; updating the code. | `lambda-permissions-and-execution-roles` | L14 | ✅ |
| 8.3 | **Lambda triggers** | `lambda-triggers` | How-to | Synchronous, asynchronous and polling (event source mappings); a schedule from EventBridge Scheduler for the nightly run; the function's resource-based policy; S3 events, function URLs and API Gateway in brief. | `lambda-triggers-and-invocations` | L14 | ✅ |
| 8.4 | **Memory, timeouts and concurrency** | `memory-timeouts-and-concurrency` | Concept | Memory buys CPU; the timeout (default and maximum); `/tmp`; environment variables; cold starts; reserved and provisioned concurrency; SnapStart in one line. | `lambda-configuration-and-limits`, `cold-starts-and-concurrency` | L14 | ✅ |
| 8.5 | **Lambda web functions** | `lambda-web-functions` | How-to | The café API's own `node:http` server on Lambda without a handler: the endpoint variable, the HTTPS endpoint, revisions, several requests per environment; where web functions are available (decision 3). | *(new)* |  | ✅ |

### 9. Storage

_Amazon S3 and the other storage services: buckets, classes, versions and who may read what._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 9.1 | **Storage on AWS** | `storage-on-aws` | Concept | Block, file and object storage: EBS (recap), EFS, FSx, S3; moving data in (DataSync, Transfer Family, Storage Gateway, Snow devices) in brief; what the café stores where. | *(new)* |  | ✅ |
| 9.2 | **S3 buckets and objects** | `s3-buckets-and-objects` | How-to | Bucket names and Regions, keys that look like folders, durability and strong consistency; `aws s3` (`mb`, `cp`, `ls`, `sync`) vs. `aws s3api`; the café's menu photos. | `s3-buckets-and-objects`, `s3-durability-and-consistency`, `s3-basic-operations-cli` | L8 | ✅ |
| 9.3 | **Storage classes and lifecycle** | `storage-classes-and-lifecycle` | How-to | Standard, Intelligent-Tiering, Standard-IA, One Zone-IA, the Glacier classes and Express One Zone (storage price vs. retrieval, minimum days); a lifecycle rule that moves old receipts down and finally deletes them. | `s3-storage-classes`, `s3-lifecycle-management` | L12 | ✅ |
| 9.4 | **Versioning and Object Lock** | `versioning-and-object-lock` | How-to | Versioning and delete markers; getting a deleted photo back; Object Lock retention for receipts (governance vs. compliance mode); replication in brief. | `s3-versioning-and-object-lock` | L12 | ✅ |
| 9.5 | **S3 access** | `s3-access` | How-to | Private by default (Block Public Access, Object Ownership with ACLs disabled, default encryption); bucket policies vs. IAM policies; a presigned URL for one photo; CORS for the order page. | `s3-security-and-block-public-access`, `s3-bucket-policies-and-cors` | L8, L12 | ✅ |

### 10. Relational databases

_Managed databases on AWS, with the café's PostgreSQL on Amazon RDS._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 10.1 | **Databases on AWS** | `databases-on-aws` | Concept | Managed vs. running your own on EC2; relational vs. NoSQL; RDS engines, Aurora, DynamoDB, ElastiCache and the special-purpose databases in brief; what the café picks. | `managed-databases-overview` | L13 | ✅ |
| 10.2 | **Amazon RDS for PostgreSQL** | `amazon-rds-for-postgresql` | How-to | A DB instance for the café's orders: instance class, storage, `--manage-master-user-password`, not publicly accessible, a security group that admits only the API; the API's connection settings and TLS. | `amazon-rds-architecture` | L13 | ✅ |
| 10.3 | **RDS availability and backups** | `rds-availability-and-backups` | Concept | Multi-AZ deployments and failover; read replicas (asynchronous, scaling reads, another Region); automated backups, point-in-time restore to a new instance, snapshots. | `rds-multi-az-vs-read-replicas` | L13 | ✅ |
| 10.4 | **Amazon Aurora** | `amazon-aurora` | Concept | Aurora's shared storage across three zones; Aurora PostgreSQL-compatible; Serverless v2; Global Database and Aurora DSQL in brief; when the café would move. | `amazon-aurora-storage` | L13 | ✅ |

### 11. Amazon VPC

_The café's own network: subnets, routes, gateways and the rules that let traffic in._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 11.1 | **VPCs and subnets** | `vpcs-and-subnets` | How-to | Address ranges in plain words (CIDR); the default VPC vs. the café's own (`10.0.0.0/16`); public and private subnets in two zones; the addresses AWS keeps in every subnet. | `vpc-architecture-and-cidrs`, `subnets-public-and-private` | L9 | ✅ |
| 11.2 | **Route tables and gateways** | `route-tables-and-gateways` | How-to | Route tables; the internet gateway (what makes a subnet public); a NAT gateway for private subnets and what it costs; egress-only gateways for IPv6 in brief. | `internet-and-nat-gateways` | L9 | ✅ |
| 11.3 | **Security groups and network ACLs** | `security-groups-and-network-acls` | How-to | Stateful vs. stateless; security groups that reference each other (ALB → API → database); network ACL rule order and ephemeral ports; the café's three groups. | `security-groups-vs-nacls` | L9 | ✅ |
| 11.4 | **Traffic that doesn't arrive** | `traffic-that-doesnt-arrive` | Fix it | The API can't reach the database: the wrong security-group source, a network ACL, a missing route; Reachability Analyzer and VPC Flow Logs (`REJECT` records). | `vpc-flow-logs-and-troubleshooting` | L9 | ✅ |
| 11.5 | **VPC endpoints and connections** | `vpc-endpoints-and-connections` | Concept | A gateway endpoint so private instances reach S3 without a NAT gateway; interface endpoints (PrivateLink); VPC peering and Transit Gateway; Site-to-Site VPN, Client VPN and Direct Connect for the café's shops. | `vpc-peering-and-endpoints` | L9 | ✅ |

### 12. Access for applications

_Permissions for code instead of people: least privilege, roles for EC2 and reading Access Denied._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 12.1 | **Least privilege** | `least-privilege` | How-to | Narrowing the developers' and the API's policies: conditions, the full evaluation order (identity and resource policies, permissions boundaries, SCPs in brief); IAM Access Analyzer and last-accessed information. | `iam-least-privilege` | L5 | ✅ |
| 12.2 | **Roles for EC2** | `roles-for-ec2` | How-to | An instance profile for the café API; IMDSv2 and how the SDK finds credentials; the API reads menu photos from S3 with the AWS SDK for JavaScript v3 and no keys; Session Manager now works. | `ec2-instance-profiles-and-metadata`, `aws-sdks-and-programmatic-access` | L6, L10 | ✅ |
| 12.3 | **Access denied** | `access-denied` | Fix it | `AccessDenied` and `UnauthorizedOperation`: reading the message (which policy type denied), no allow, an explicit deny, a bucket policy, the wrong role (`aws sts get-caller-identity`), `decode-authorization-message`. | *(new)* |  | ✅ |

### 13. Secrets and configuration

_Passwords and settings out of the code, and the whole ordering app on AWS._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 13.1 | **Secrets Manager and Parameter Store** | `secrets-manager-and-parameter-store` | How-to | The database password RDS keeps in Secrets Manager; reading it from the API with the instance role; rotation; settings that aren't secret (`SHOP_NAME`) in Parameter Store; SecureString; when each fits. | `secrets-manager-vs-parameter-store` | L20 | ✅ |
| 13.2 | **A leaked access key** | `a-leaked-access-key` | Fix it | An access key pushed to GitHub: what AWS does (notification, quarantine policy), what you do first (deactivate, then delete), checking CloudTrail for misuse, replacing keys with roles and `aws login`; secret scanning. | *(new)* |  | ✅ |
| 13.3 | **Project: the café's ordering app on AWS** | `project-ordering-app` | Project | The café's VPC; the API in an Auto Scaling group behind an ALB with an instance role; RDS for PostgreSQL in private subnets with its password in Secrets Manager; menu photos in S3 through a gateway endpoint; the nightly report as a scheduled Lambda function; tags and a budget; delete it all at the end. | *(new)* |  | ✅ |

## Track: AWS in production (advanced)

_Deep dives in any order, with chapter 24 last: containers, DynamoDB, messaging, monitoring, IaC, CI/CD, security, governance and reliability._

### 14. Containers

_Images in Amazon ECR, running them on ECS and Fargate, and where EKS fits._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 14.1 | **Containers on AWS** | `containers-on-aws` | Concept | ECS vs. EKS; Fargate vs. EC2 capacity; ECS Express Mode; App Runner's status; Lightsail containers in one line; which fits the café image from the Docker course. | *(new)* | L23 | ✅ |
| 14.2 | **Amazon ECR** | `amazon-ecr` | How-to | A private repository for the café image; signing Docker in with `aws ecr get-login-password`; pushing; lifecycle policies; basic and enhanced scanning. | `containers-on-aws-and-ecr` | L23 | ✅ |
| 14.3 | **Amazon ECS and Fargate** | `amazon-ecs-and-fargate` | How-to | Cluster, task definition, service; the task execution role vs. the task role; the café API on Fargate behind an ALB; Express Mode as the short path. | `amazon-ecs-and-fargate` | L23 | ✅ |
| 14.4 | **Amazon EKS** | `amazon-eks` | Concept | What EKS runs for you (control plane) and what is yours (nodes, upgrades); managed node groups, Fargate and EKS Auto Mode; version support; links to the Kubernetes course. | `amazon-eks-kubernetes` | L23 | ✅ |

### 15. Amazon DynamoDB

_A NoSQL database with no servers: tables, keys and when to pick it over RDS._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 15.1 | **Amazon DynamoDB** | `amazon-dynamodb` | Concept | Tables, items and attributes; partition and sort keys; on-demand vs. provisioned capacity; designing from access patterns; when the café uses DynamoDB (loyalty stamps) and when RDS. | `amazon-dynamodb-essentials`, `choosing-rds-vs-dynamodb` | L13 | ✅ |
| 15.2 | **DynamoDB tables** | `dynamodb-tables` | How-to | The loyalty table: `create-table`, `put-item`, `get-item`, `query`, a conditional write, a global secondary index, TTL; run for real against DynamoDB local. | *(new)* |  | ✅ |

### 16. Messaging and events

_Queues, topics and events that let parts of the café work without waiting for each other._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 16.1 | **Loose coupling** | `loose-coupling` | Concept | Why the order form shouldn't wait for the kitchen printer; queues, topics and event buses; the café's order flow (stepped diagram). | `loosely-coupled-architectures` | L18 | ✅ |
| 16.2 | **Amazon SQS** | `amazon-sqs` | How-to | A queue for new orders: send, receive, delete; visibility timeout; a dead-letter queue; standard vs. FIFO; a Lambda function that reads the queue. | `amazon-sqs-queues` | L18 | ✅ |
| 16.3 | **Amazon SNS** | `amazon-sns` | How-to | A topic for "order placed": an e-mail subscription for the owner, fan-out to SQS, message filtering. | `amazon-sns-pubsub` | L18 | ✅ |
| 16.4 | **Amazon EventBridge** | `amazon-eventbridge` | How-to | Event buses, rules and event patterns; AWS events (an instance stopped) and the café's own events; schedules (recap of 8.3); Pipes in brief. | `amazon-eventbridge-event-bus` | L18 | ✅ |

### 17. Monitoring

_Metrics, logs, alarms, traces and an audit trail: knowing what the café is doing._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 17.1 | **CloudWatch metrics** | `cloudwatch-metrics` | How-to | Metrics, namespaces, dimensions and statistics; the ALB's and the database's metrics; a custom metric for orders; a dashboard. | `cloudwatch-metrics-and-dashboards` | L15 | ✅ |
| 17.2 | **CloudWatch Logs** | `cloudwatch-logs` | How-to | Log groups and streams; retention (the default keeps logs forever); the CloudWatch agent on the café's instances; Logs Insights queries. | `cloudwatch-logs-and-insights` | L15 | ✅ |
| 17.3 | **CloudWatch alarms** | `cloudwatch-alarms` | How-to | Alarm states; thresholds that matter (5xx from the ALB, failed orders) instead of CPU spikes; SNS notifications; composite alarms; avoiding alert fatigue. | `cloudwatch-alarms-and-notifications` | L15 | ✅ |
| 17.4 | **Tracing** | `tracing` | How-to | Following one order through the ALB, the API and the database; OpenTelemetry for Node.js and X-Ray; the X-Ray SDKs and daemon in maintenance mode since 25 February 2026 (security fixes only). | `tracing-an-end-to-end-request` | L24 | ✅ |
| 17.5 | **AWS CloudTrail** | `aws-cloudtrail` | How-to | Who did what: event history, a trail to S3, finding who deleted a bucket; CloudTrail Lake and AWS Config in brief. | `aws-cloudtrail-auditing` | L15 | ✅ |

### 18. Infrastructure as code

_The café described in files: CloudFormation templates and stacks, and the AWS CDK._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 18.1 | **Infrastructure as code** | `infrastructure-as-code` | Concept | Declarative files instead of clicks; idempotent deployments and drift; CloudFormation, the CDK, SAM and Terraform compared. | `iac-principles-and-benefits`, `comparing-iac-tools` | L16 | ✅ |
| 18.2 | **CloudFormation templates** | `cloudformation-templates` | How-to | Sections (only `Resources` is required), parameters, `!Ref`, `!GetAtt`, `!Sub`, outputs: the café's bucket and table in YAML; checking with cfn-lint. | `cloudformation-templates` | L16 | ✅ |
| 18.3 | **CloudFormation stacks** | `cloudformation-stacks` | How-to | `aws cloudformation deploy`; change sets before every change; rollback; drift detection; `DeletionPolicy`; outputs and exports; nested stacks in brief. | `cloudformation-stacks-and-changesets` | L16 | ✅ |
| 18.4 | **AWS CDK** | `aws-cdk` | How-to | The same infrastructure in TypeScript: an app, stacks and constructs (L1, L2, patterns); `cdk synth` and the template it writes; `cdk diff`, `cdk deploy`, bootstrapping. | *(new)* |  | ✅ |

### 19. CI/CD

_Deploying from GitHub without stored keys, with reviews before production._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 19.1 | **GitHub Actions and AWS** | `github-actions-and-aws` | How-to | Build, test, deploy on GitHub Actions or AWS CodePipeline; signing in without stored keys: an IAM OIDC identity provider, a role whose trust policy names the repository and branch, `permissions: id-token: write`, `aws-actions/configure-aws-credentials`. | *(new)* |  | ✅ |
| 19.2 | **Deployment workflows** | `deployment-workflows` | How-to | A workflow that deploys the CloudFormation stack and then the café API; GitHub environments with required reviewers for production; links to the CI/CD Pipelines course. | *(new)* |  | ✅ |

### 20. DNS and content delivery

_The café's domain name in Route 53 and a CloudFront distribution in front._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 20.1 | **Amazon Route 53** | `amazon-route-53` | How-to | Hosted zones and records; alias records to an ALB or CloudFront; routing policies (simple, weighted, latency, failover, geolocation) and health checks; registering a domain (it costs money). | `route-53-hosted-zones-and-records`, `route-53-routing-policies` | L17 | ✅ |
| 20.2 | **Amazon CloudFront** | `amazon-cloudfront` | How-to | A distribution in front of the café: the menu bucket made private again with origin access control, the ALB as a second origin, cache behaviours and TTLs, invalidations, HTTPS with an ACM certificate (issued in us-east-1). | `cloudfront-cdn-and-caching`, `cloudfront-security-and-certificates` | L17 | ✅ |

### 21. Security

_Layers of defense, encryption with AWS KMS, and the services that watch for threats._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 21.1 | **Defense in depth** | `defense-in-depth` | Concept | Layers from the edge to the data, mapped to what the café already has; Zero Trust ideas in brief. | `defense-in-depth-on-aws` | L20 | ✅ |
| 21.2 | **Encryption and AWS KMS** | `encryption-and-aws-kms` | Concept | Encryption at rest (S3 by default, EBS, RDS) and in transit (TLS); AWS managed vs. customer managed keys; envelope encryption; key policies. | `aws-kms-and-envelope-encryption` | L20 | ✅ |
| 21.3 | **Threat detection and protection** | `threat-detection-and-protection` | Concept | GuardDuty, Inspector, Security Hub, Macie and Detective in one table; AWS WAF on the ALB or CloudFront; Shield Standard vs. Shield Advanced. | `security-services-guardduty-waf-shield` | L20 | ✅ |

### 22. Governance and cost

_Many accounts under one organization, and keeping the bill down._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 22.1 | **AWS Organizations** | `aws-organizations` | Concept | One account per environment; organizational units; service control and resource control policies; consolidated billing; Control Tower landing zones; IAM Identity Center for people (and why creating an organization ends the free plan). | *(new)* |  | ✅ |
| 22.2 | **Cost optimization** | `cost-optimization` | Concept | Cost Explorer and cost allocation tags; rightsizing with Compute Optimizer; Savings Plans vs. Reserved Instances; Spot for batch work; Trusted Advisor and Cost Optimization Hub; turning things off at night. | `cost-optimization-levers` | L22 | ✅ |

### 23. Reliability

_Staying up when a server or a zone fails, backups, and recovering from disasters._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 23.1 | **High availability** | `high-availability` | Concept | High availability vs. fault tolerance; the café's single points of failure and the Multi-AZ fix for each; what an AWS SLA promises. | `ha-fault-tolerance-redundancy`, `multi-az-resilience-patterns` | L19 | ✅ |
| 23.2 | **Backups and recovery objectives** | `backups-and-recovery-objectives` | How-to | RTO and RPO for the café; AWS Backup (backup plan, vault, rules, a copy in another Region); a restore drill. | `rto-and-rpo-metrics` | L19 | ✅ |
| 23.3 | **Disaster recovery strategies** | `disaster-recovery-strategies` | Concept | Backup and restore, pilot light, warm standby, multi-site active/active: cost vs. recovery time; what a whole Region going down looks like (AWS's own post-event summaries). | `disaster-recovery-strategies` | L19 | ✅ |

### 24. Architecture

_The Well-Architected Framework, moving to the cloud, and the café in production._

| # | Lesson | Slug | Kind | Content | Old bites | Old lessons | Status |
|---|---|---|---|---|---|---|---|
| 24.1 | **AWS Well-Architected Framework** | `aws-well-architected-framework` | Concept | The six pillars as questions to ask about the café; design principles; trade-offs between pillars; the Well-Architected Tool and lenses. | `well-architected-framework-overview`, `the-six-pillars-of-architecture`, `architectural-trade-offs` | L21, L24 | ✅ |
| 24.2 | **Cloud adoption and migration** | `cloud-adoption-and-migration` | Concept | The AWS Cloud Adoption Framework's six perspectives and four phases; the 7 Rs for the café's old systems; AWS Transform MGN, DMS, DataSync and AWS Transform in brief. | *(new)* |  | ✅ |
| 24.3 | **Project: the café's production infrastructure** | `project-production-infrastructure` | Project | Part 1: lesson 13.3's app as one CloudFormation stack, cafe-prod, of nested network, data and app stacks; RDS Multi-AZ with a managed secret; a deploy script; a failover test and a rolling release by instance refresh. | *(new)* | L24 | ✅ |
| 24.4 | **Project: the café in production** | `project-cafe-in-production` | Project | Part 2: CloudFront with origin access control, an alarm, a budget and AWS Backup with a copy in Frankfurt as nested stacks; a GitHub pipeline through a CloudFormation service role; a Well-Architected review; the full clean-up. | `three-tier-web-architecture`, `verifying-against-the-six-pillars` | L24 | ✅ |

## Old React lessons

| Old | Slug | New lessons |
|---|---|---|
| L1 | `what-is-aws-and-cloud` | cloud-computing, cloud-service-models, cloud-deployment-models, amazon-web-services |
| L2 | `aws-global-infrastructure` | regions, availability-zones, edge-locations |
| L3 | `aws-accounts-and-free-tier` | aws-accounts, administrative-user, budgets-and-billing-alerts |
| L4 | `shared-responsibility-model` | shared-responsibility-model |
| L5 | `iam-fundamentals` | iam-users-and-groups, iam-policies, iam-roles, least-privilege |
| L6 | `interacting-with-aws` | aws-management-console, aws-cli, roles-for-ec2 |
| L7 | `ec2-fundamentals` | ec2-instances, instance-types-and-ebs-volumes |
| L8 | `s3-fundamentals` | s3-buckets-and-objects, s3-access |
| L9 | `vpc-and-networking` | vpcs-and-subnets, route-tables-and-gateways, security-groups-and-network-acls, traffic-that-doesnt-arrive, vpc-endpoints-and-connections |
| L10 | `ec2-in-depth` | instance-types-and-ebs-volumes, ec2-costs, roles-for-ec2 |
| L11 | `load-balancing-and-auto-scaling` | elastic-load-balancing, application-load-balancers, auto-scaling-groups |
| L12 | `s3-in-depth` | storage-classes-and-lifecycle, versioning-and-object-lock, s3-access |
| L13 | `databases-on-aws` | databases-on-aws, amazon-rds-for-postgresql, rds-availability-and-backups, amazon-aurora, amazon-dynamodb |
| L14 | `lambda-and-serverless` | aws-lambda, lambda-functions, lambda-triggers, memory-timeouts-and-concurrency |
| L15 | `monitoring-with-cloudwatch` | cloudwatch-metrics, cloudwatch-logs, cloudwatch-alarms, aws-cloudtrail |
| L16 | `infrastructure-as-code` | infrastructure-as-code, cloudformation-templates, cloudformation-stacks |
| L17 | `dns-and-content-delivery` | amazon-route-53, amazon-cloudfront |
| L18 | `decoupling-with-messaging` | loose-coupling, amazon-sqs, amazon-sns, amazon-eventbridge |
| L19 | `high-availability-and-dr` | high-availability, backups-and-recovery-objectives, disaster-recovery-strategies |
| L20 | `security-in-depth` | defense-in-depth, encryption-and-aws-kms, threat-detection-and-protection, secrets-manager-and-parameter-store |
| L21 | `well-architected-framework` | aws-well-architected-framework |
| L22 | `cost-optimization` | cost-optimization, aws-pricing, budgets-and-billing-alerts |
| L23 | `containers-on-aws` | containers-on-aws, amazon-ecr, amazon-ecs-and-fargate, amazon-eks, compute-options |
| L24 | `capstone-well-architected-web-app` | project-cafe-in-production, aws-well-architected-framework, tracing |

**24 chapters, 86 lessons**, 86 written.
