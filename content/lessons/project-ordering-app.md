---
slug: project-ordering-app
title: "Project: the café's ordering app on AWS"
topic: secrets-and-configuration
kind: build
summary: "Track 2 in one project: the café's own VPC, the API in an Auto Scaling group behind an ALB, PostgreSQL on RDS, photos in S3, a nightly Lambda report."
goal: "Build the café's ordering app across two zones with no keys or passwords in code or settings, check every part, and delete it all in the right order."
requires: [secrets-manager-and-parameter-store, roles-for-ec2, auto-scaling-groups, route-tables-and-gateways]
api: ["aws ec2 create-nat-gateway", "aws ec2 create-launch-template", "aws rds create-db-instance"]
aliases: []
tags: [project, vpc, alb, auto-scaling, rds, lambda]
related: [auto-scaling-groups, amazon-rds-for-postgresql, secrets-manager-and-parameter-store, vpc-endpoints-and-connections]
---
## What you'll build

The café's ordering app, built from Track 2, with **no access key or password** in the code, the
settings or the servers' start-up script:

- The café's own **VPC** across two zones (lessons 11.1–11.2): public subnets for the load
  balancer, private subnets for the API and the database, a NAT gateway for the way out, and an
  **S3 gateway endpoint** so traffic to S3 skips the NAT gateway (lesson 11.5).
- The **API** on two EC2 instances in an **Auto Scaling group** (lesson 7.3), behind an
  **Application Load Balancer** (lesson 7.2), with **`cafe-api-role`** (lesson 12.2).
- The **orders** in **RDS for PostgreSQL** (lesson 10.2), its password in **Secrets Manager**
  (lesson 13.1), and the shop's name in **Parameter Store**.
- The **menu photos** and the API's release package in **S3** (chapter 9).
- The **nightly report** as a scheduled **Lambda** function (lessons 8.2–8.3).
- **Security groups** that chain internet → ALB → API → database (lesson 11.3).

```flow
web: Customers | browser or phone @neutral
alb: cafe-alb | public subnets @primary
api: cafe-api-asg | private subnets, cafe-api-role @blue
db: cafe-db | PostgreSQL, private @green
s3: S3 | photos, release @amber
web -> alb: HTTP :80
alb -> api: HTTP :80
api -> db: TLS :5432
api -> s3: gateway endpoint
```

**Why private subnets need a NAT gateway.** The instances must reach Secrets Manager and Systems
Manager, which live outside the VPC. Amazon Linux 2023's package repositories are hosted in S3, so
`dnf` works through the S3 gateway endpoint alone, but the other services need a NAT gateway (or one
interface endpoint per service). This project uses **one** zonal NAT gateway; for production, AWS
suggests one per zone or a **regional** NAT gateway, which spans zones by itself.

**Cost:** this is the most expensive thing in the course. The NAT gateway and the load balancer are
charged for every hour they exist, and so is the NAT gateway's public IPv4 address; add two
instances, the database and the secret. On the free plan, credits pay. Build it, check it, and
delete it the same day.

## Steps

You need the AWS CLI signed in as your administrative user, **Node.js 24** and npm on your computer,
the Session Manager plugin (lesson 12.2), a small `latte.jpg`, `trust-policy.json` from lesson 4.4,
and the `cafe-report` folder with its three policy files from lessons 8.2–8.3. Use **one terminal**
from start to finish: the clean-up needs its variables.

**Step 1. The API, packaged.** In a new folder `cafe-api`, save `db.js` from lesson 13.1: it reads
the password from Secrets Manager, and again after a rotation. Then add two more files.

`routes.js` holds the API's routes, with lesson 7.2's `/health`:

```javascript
// cafe-api/routes.js
const { query } = require("./db");

const menu = { latte: 3.5, tea: 2.2, scone: 2.8 };

module.exports = {
  "GET /health": async () => [200, "ok"],
  "GET /menu": async () => [200, { shop: process.env.SHOP_NAME, items: menu }],
  "GET /orders": async (url) => {
    const { rows } = await query(
      "SELECT item, qty FROM orders WHERE placed_at::date = $1", [url.searchParams.get("day")]);
    return [200, rows.map((o) => ({ ...o, price: menu[o.item] }))];
  },
  "POST /orders": async (url, body) => {
    const { item, qty = 1, table = null } = JSON.parse(body || "{}");
    if (!Object.hasOwn(menu, item)) return [400, { error: "not on the menu" }];
    await query("INSERT INTO orders (item, qty, table_no) VALUES ($1, $2, $3)",
      [item, qty, table]);
    return [201, { ordered: item, qty }];
  },
};
```

`server.js` serves the routes, and streams photos from S3 with the role's credentials:

```javascript
// cafe-api/server.js
const http = require("node:http");
const { S3Client, GetObjectCommand } = require("@aws-sdk/client-s3");
const routes = require("./routes");
const s3 = new S3Client({});
http.createServer(async (req, res) => {
  const url = new URL(req.url, "http://cafe");
  let body = ""; for await (const chunk of req) body += chunk;
  try {
    if (req.method === "GET" && url.pathname.startsWith("/photos/")) {
      const Key = "menu/" + url.pathname.slice("/photos/".length);
      const photo = await s3.send(new GetObjectCommand({ Bucket: process.env.PHOTOS, Key }));
      res.writeHead(200, { "content-type": photo.ContentType });
      return photo.Body.pipe(res);
    }
    const route = routes[`${req.method} ${url.pathname}`];
    const [code, out] = route ? await route(url, body) : [404, { error: "not found" }];
    const text = typeof out === "string";
    res.writeHead(code, { "content-type": text ? "text/plain" : "application/json" });
    res.end(text ? out : JSON.stringify(out));
  } catch (err) {
    console.error(err);
    res.writeHead(err.$metadata?.httpStatusCode ?? 500).end();
  }
}).listen(80);
```

Then install the libraries, add RDS's certificate bundle (lesson 10.2), and package it all:

```bash
cd cafe-api
npm init -y
npm install pg @aws-sdk/client-s3 @aws-sdk/client-secrets-manager
curl -sO https://truststore.pki.rds.amazonaws.com/eu-west-1/eu-west-1-bundle.pem
tar czf ../cafe-api.tgz server.js routes.js db.js package.json node_modules eu-west-1-bundle.pem
cd ..
```

**Step 2. The network, part 1:** the VPC, four subnets and the internet gateway. Two small
functions save typing; the names match lesson 11.1:

```bash
export AWS_REGION=eu-west-1
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
tag() { echo "ResourceType=$1,Tags=[{Key=Name,Value=$2},{Key=Project,Value=cafe}]"; }
VPC=$(aws ec2 create-vpc --cidr-block 10.0.0.0/16 \
  --tag-specifications "$(tag vpc cafe-vpc)" --query Vpc.VpcId --output text)
subnet() {
  aws ec2 create-subnet --vpc-id "$VPC" --cidr-block "$1" --availability-zone "$2" \
    --tag-specifications "$(tag subnet "$3")" --query Subnet.SubnetId --output text
}
PUB_A=$(subnet 10.0.1.0/24 eu-west-1a cafe-public-a)
PUB_B=$(subnet 10.0.2.0/24 eu-west-1b cafe-public-b)
PRIV_A=$(subnet 10.0.11.0/24 eu-west-1a cafe-private-a)
PRIV_B=$(subnet 10.0.12.0/24 eu-west-1b cafe-private-b)
IGW=$(aws ec2 create-internet-gateway \
  --tag-specifications "$(tag internet-gateway cafe-igw)" \
  --query InternetGateway.InternetGatewayId --output text)
aws ec2 attach-internet-gateway --internet-gateway-id "$IGW" --vpc-id "$VPC"
```

**Step 3. The network, part 2:** route tables, the NAT gateway and the S3 endpoint:

```bash
rt() {
  aws ec2 create-route-table --vpc-id "$VPC" --tag-specifications "$(tag route-table "$1")" \
    --query RouteTable.RouteTableId --output text
}
PUB_RT=$(rt cafe-public-rt); PRIV_RT=$(rt cafe-private-rt)
aws ec2 create-route --route-table-id "$PUB_RT" \
  --destination-cidr-block 0.0.0.0/0 --gateway-id "$IGW"
for s in "$PUB_A" "$PUB_B"; do
  aws ec2 associate-route-table --route-table-id "$PUB_RT" --subnet-id "$s"; done
for s in "$PRIV_A" "$PRIV_B"; do
  aws ec2 associate-route-table --route-table-id "$PRIV_RT" --subnet-id "$s"; done
EIP=$(aws ec2 allocate-address --domain vpc --query AllocationId --output text)
NAT=$(aws ec2 create-nat-gateway --subnet-id "$PUB_A" --allocation-id "$EIP" \
  --tag-specifications "$(tag natgateway cafe-nat)" \
  --query NatGateway.NatGatewayId --output text)
aws ec2 wait nat-gateway-available --nat-gateway-ids "$NAT"
aws ec2 create-route --route-table-id "$PRIV_RT" \
  --destination-cidr-block 0.0.0.0/0 --nat-gateway-id "$NAT"
aws ec2 create-vpc-endpoint --vpc-id "$VPC" --vpc-endpoint-type Gateway \
  --service-name "com.amazonaws.$AWS_REGION.s3" --route-table-ids "$PRIV_RT" \
  --tag-specifications "$(tag vpc-endpoint cafe-s3-endpoint)"
```

**Step 4. Security groups and the database.** Each group admits only the one before it. The
database takes several minutes, so it starts now:

```bash
sg() {
  aws ec2 create-security-group --vpc-id "$VPC" --group-name "$1" --description "$2" \
    --tag-specifications "$(tag security-group "$1")" --query GroupId --output text
}
ALB_SG=$(sg cafe-alb-sg "Cafe ALB: HTTP from anywhere")
API_SG=$(sg cafe-api-sg "Cafe API: HTTP from the ALB only")
DB_SG=$(sg cafe-db-sg "Cafe database: PostgreSQL from the API only")
aws ec2 authorize-security-group-ingress --group-id "$ALB_SG" --protocol tcp --port 80 --cidr 0.0.0.0/0
aws ec2 authorize-security-group-ingress --group-id "$API_SG" --protocol tcp --port 80 --source-group "$ALB_SG"
aws ec2 authorize-security-group-ingress --group-id "$DB_SG" --protocol tcp --port 5432 --source-group "$API_SG"
aws rds create-db-subnet-group --db-subnet-group-name cafe-db-subnets \
  --db-subnet-group-description "Cafe database: private subnets" \
  --subnet-ids "$PRIV_A" "$PRIV_B" --tags Key=Project,Value=cafe
aws rds create-db-instance --db-instance-identifier cafe-db \
  --engine postgres --engine-version 18 --db-instance-class db.t4g.micro \
  --allocated-storage 20 --storage-type gp3 --storage-encrypted \
  --db-name cafe --master-username cafe_admin --manage-master-user-password \
  --db-subnet-group-name cafe-db-subnets --vpc-security-group-ids "$DB_SG" \
  --no-publicly-accessible --tags Key=Project,Value=cafe
```

**Step 5. The bucket, the release and the shop's name;** then wait for the database and read its
address and its secret's ARN. One bucket keeps the project small; chapter 19 gives releases their
own:

```bash
PHOTOS="cafe-photos-$RANDOM$RANDOM"
aws s3 mb "s3://$PHOTOS"
aws s3api put-bucket-tagging --bucket "$PHOTOS" --tagging 'TagSet=[{Key=Project,Value=cafe}]'
aws s3 cp latte.jpg "s3://$PHOTOS/menu/latte.jpg"
aws s3 cp cafe-api.tgz "s3://$PHOTOS/app/cafe-api.tgz"
aws ssm put-parameter --name /cafe/shop-name --type String --value "Corner Café" --overwrite
aws rds wait db-instance-available --db-instance-identifier cafe-db
DBHOST=$(aws rds describe-db-instances --db-instance-identifier cafe-db \
  --query 'DBInstances[0].Endpoint.Address' --output text)
SECRET=$(aws rds describe-db-instances --db-instance-identifier cafe-db \
  --query 'DBInstances[0].MasterUserSecret.SecretArn' --output text)
```

**Step 6. The API's role.** It may read the photos and the release, and this one secret. `AmazonSSMManagedInstanceCore`
adds Session Manager and lets the instances read parameters:

```json
// api-policy.json
{
  "Version": "2012-10-17",
  "Statement": [
    { "Sid": "PhotosAndRelease", "Effect": "Allow", "Action": "s3:GetObject",
      "Resource": ["arn:aws:s3:::BUCKET_NAME/menu/*", "arn:aws:s3:::BUCKET_NAME/app/*"] },
    { "Sid": "DatabaseSecret", "Effect": "Allow",
      "Action": "secretsmanager:GetSecretValue", "Resource": "SECRET_ARN" }
  ]
}
```

```bash
sed -e "s|BUCKET_NAME|$PHOTOS|g" -e "s|SECRET_ARN|$SECRET|" api-policy.json > api-policy.out.json
aws iam create-role --role-name cafe-api-role \
  --assume-role-policy-document file://trust-policy.json --tags Key=Project,Value=cafe
aws iam put-role-policy --role-name cafe-api-role \
  --policy-name cafe-api-access --policy-document file://api-policy.out.json
aws iam attach-role-policy --role-name cafe-api-role \
  --policy-arn arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore
aws iam create-instance-profile --instance-profile-name cafe-api-profile
aws iam add-role-to-instance-profile \
  --instance-profile-name cafe-api-profile --role-name cafe-api-role
```

**Step 7. The start-up script and the launch template.** Your shell fills in the bucket, the
database's address and the secret's ARN now: none of them is a secret. `\$` is left for the instance
to fill in at boot. `set +H` stops interactive Bash from reading the `!` in `#!/bin/bash` as a
history command:

```bash
set +H
cat > user-data.sh <<EOF
#!/bin/bash
export AWS_REGION=$AWS_REGION
dnf install -y nodejs24
mkdir -p /opt/cafe-api && cd /opt/cafe-api
aws s3 cp "s3://$PHOTOS/app/cafe-api.tgz" - | tar xz
SHOP=\$(aws ssm get-parameter --name /cafe/shop-name --query Parameter.Value --output text)
cat > /etc/systemd/system/cafe-api.service <<UNIT
[Service]
Environment=AWS_REGION=$AWS_REGION PHOTOS=$PHOTOS PGHOST=$DBHOST PGDATABASE=cafe
Environment=DB_SECRET_ARN=$SECRET
Environment="SHOP_NAME=\$SHOP"
ExecStart=/usr/bin/node-24 /opt/cafe-api/server.js
Restart=always
[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable --now cafe-api
EOF
```

A launch template wants its user data in base64:

```bash
UD=$(base64 < user-data.sh | tr -d '\n')
cat > lt-data.json <<EOF
{
  "ImageId": "resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64",
  "InstanceType": "t3.micro",
  "IamInstanceProfile": { "Name": "cafe-api-profile" },
  "SecurityGroupIds": ["$API_SG"],
  "UserData": "$UD",
  "TagSpecifications": [{ "ResourceType": "instance",
    "Tags": [{ "Key": "Name", "Value": "cafe-api" }, { "Key": "Project", "Value": "cafe" }] }]
}
EOF
aws ec2 create-launch-template --launch-template-name cafe-api-lt \
  --launch-template-data file://lt-data.json
```

**Step 8. The load balancer and the Auto Scaling group.** The ALB sits in the public subnets as in
lesson 7.2; the group launches instances in the private subnets and replaces any the ALB finds
unhealthy:

```bash
TG=$(aws elbv2 create-target-group --name cafe-api-tg \
  --protocol HTTP --port 80 --vpc-id "$VPC" --health-check-path /health \
  --tags Key=Project,Value=cafe --query 'TargetGroups[0].TargetGroupArn' --output text)
ALB=$(aws elbv2 create-load-balancer --name cafe-alb \
  --subnets "$PUB_A" "$PUB_B" --security-groups "$ALB_SG" --tags Key=Project,Value=cafe \
  --query 'LoadBalancers[0].LoadBalancerArn' --output text)
aws elbv2 create-listener --load-balancer-arn "$ALB" --protocol HTTP --port 80 \
  --default-actions Type=forward,TargetGroupArn="$TG"
URL="http://$(aws elbv2 describe-load-balancers --load-balancer-arns "$ALB" \
  --query 'LoadBalancers[0].DNSName' --output text)"
aws autoscaling create-auto-scaling-group --auto-scaling-group-name cafe-api-asg \
  --launch-template 'LaunchTemplateName=cafe-api-lt,Version=$Latest' \
  --min-size 2 --max-size 4 --desired-capacity 2 \
  --vpc-zone-identifier "$PRIV_A,$PRIV_B" --target-group-arns "$TG" \
  --health-check-type ELB --health-check-grace-period 300
```

**Step 9. The nightly report.** In the `cafe-report` folder, replace `index.mjs` with a version
that fetches the day's orders from the API:

```javascript
// cafe-report/index.mjs
export const handler = async () => {
  const day = new Date().toISOString().slice(0, 10);
  const res = await fetch(`${process.env.API_URL}/orders?day=${day}`);
  const orders = await res.json();
  const total = orders.reduce((sum, o) => sum + o.price * o.qty, 0);
  const report = { day, orders: orders.length, total: Math.round(total * 100) / 100 };
  console.log(JSON.stringify(report));
  return report;
};
```

Then the function, its role and the schedule, as in lessons 8.2 and 8.3. If `cafe-report-role`
still exists from chapter 8, `create-role` says `EntityAlreadyExists`: carry on.

```bash
cd cafe-report && zip report.zip index.mjs
aws iam create-role --role-name cafe-report-role \
  --assume-role-policy-document file://lambda-trust-policy.json --tags Key=Project,Value=cafe
aws iam attach-role-policy --role-name cafe-report-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
sleep 10
aws lambda create-function --function-name cafe-nightly-report \
  --runtime nodejs24.x --handler index.handler --zip-file fileb://report.zip \
  --role "arn:aws:iam::$ACCOUNT_ID:role/cafe-report-role" \
  --environment "Variables={API_URL=$URL}" --tags Project=cafe
sed "s/ACCOUNT_ID/$ACCOUNT_ID/" scheduler-trust-policy.json > scheduler-trust.json
sed "s/ACCOUNT_ID/$ACCOUNT_ID/" invoke-report-policy.json > invoke-report.json
aws iam create-role --role-name cafe-scheduler-role \
  --assume-role-policy-document file://scheduler-trust.json
aws iam put-role-policy --role-name cafe-scheduler-role \
  --policy-name invoke-nightly-report --policy-document file://invoke-report.json
sleep 10
aws scheduler create-schedule --name cafe-nightly \
  --schedule-expression 'cron(0 23 * * ? *)' --schedule-expression-timezone Europe/Dublin \
  --target "Arn=arn:aws:lambda:$AWS_REGION:$ACCOUNT_ID:function:cafe-nightly-report,RoleArn=arn:aws:iam::$ACCOUNT_ID:role/cafe-scheduler-role" \
  --flexible-time-window Mode=OFF
cd ..
```

Everything carries `Project=cafe`, so the budget from lesson 5.2 and Cost Explorer's **Tag:
Project** grouping show what this project costs.

## Check your work

Give the instances five minutes to install Node.js and start.

**The targets are healthy, and the API works end to end:** the shop's name from Parameter Store, an
order in PostgreSQL, a photo from S3 through the gateway endpoint:

```bash
aws elbv2 describe-target-health --target-group-arn "$TG" \
  --query 'TargetHealthDescriptions[].TargetHealth.State' --output text
curl "$URL/menu"
curl -X POST "$URL/orders" -d '{"item":"latte","qty":2,"table":4}'
curl "$URL/orders?day=$(date -u +%F)"
curl -o check.jpg -w '%{http_code} %{content_type}\n' "$URL/photos/latte.jpg"
```

The first line shows `healthy` twice (if not, lesson 7.4's checklist applies). The menu shows
`"shop":"Corner Café"`, the order comes back with its price, and the photo answers `200 image/jpeg`.

**The report runs.** `aws lambda invoke --function-name cafe-nightly-report out.json` writes a report
with today's order to `out.json`. `aws scheduler get-schedule --name cafe-nightly` shows it's
`ENABLED`.

**No secrets anywhere.** Open `user-data.sh`: it holds the database's address and the secret's
ARN, never the password. The instances have no public IP addresses and port 22 is closed; still,
`aws ssm start-session --target <instance-id>` opens a shell, through the NAT gateway.

**It survives a rotation.** Rotate the password with lesson 13.1's `modify-db-instance` command,
wait a minute, and place another order: the first new connection fails with `28P01`, `db.js`
re-reads the secret, and the order goes through.

**It heals.** Terminate one of the two instances in the EC2 console. Within minutes the Auto
Scaling group launches a replacement, and the target group shows two healthy targets again.

**It's gone when you're done.** Order matters: instances and the load balancer before their
security groups, the NAT gateway before its address, everything before the VPC. First the
report and the compute:

```bash
aws scheduler delete-schedule --name cafe-nightly
aws lambda delete-function --function-name cafe-nightly-report
aws logs delete-log-group --log-group-name /aws/lambda/cafe-nightly-report
aws iam delete-role-policy --role-name cafe-scheduler-role --policy-name invoke-nightly-report
aws iam delete-role --role-name cafe-scheduler-role
aws iam detach-role-policy --role-name cafe-report-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam delete-role --role-name cafe-report-role
aws autoscaling delete-auto-scaling-group --auto-scaling-group-name cafe-api-asg --force-delete
aws elbv2 delete-load-balancer --load-balancer-arn "$ALB"
aws rds delete-db-instance --db-instance-identifier cafe-db \
  --skip-final-snapshot --delete-automated-backups
aws ec2 delete-nat-gateway --nat-gateway-id "$NAT"
aws elbv2 wait load-balancers-deleted --load-balancer-arns "$ALB"
aws elbv2 delete-target-group --target-group-arn "$TG"
aws ec2 wait instance-terminated \
  --filters Name=tag:aws:autoscaling:groupName,Values=cafe-api-asg
aws ec2 delete-launch-template --launch-template-name cafe-api-lt
aws ec2 wait nat-gateway-deleted --nat-gateway-ids "$NAT"
aws ec2 release-address --allocation-id "$EIP"
aws rds wait db-instance-deleted --db-instance-identifier cafe-db
aws rds delete-db-subnet-group --db-subnet-group-name cafe-db-subnets
```

Then the network, the role, the bucket and the parameter (the secret went with the database). If
a security group is still "in use", the load balancer's network interfaces
are still going away; wait a minute and run that line again:

```bash
EP=$(aws ec2 describe-vpc-endpoints --filters Name=vpc-id,Values="$VPC" \
  --query 'VpcEndpoints[0].VpcEndpointId' --output text)
aws ec2 delete-vpc-endpoints --vpc-endpoint-ids "$EP"
for g in "$DB_SG" "$API_SG" "$ALB_SG"; do aws ec2 delete-security-group --group-id "$g"; done
for s in "$PUB_A" "$PUB_B" "$PRIV_A" "$PRIV_B"; do aws ec2 delete-subnet --subnet-id "$s"; done
for t in "$PUB_RT" "$PRIV_RT"; do aws ec2 delete-route-table --route-table-id "$t"; done
aws ec2 detach-internet-gateway --internet-gateway-id "$IGW" --vpc-id "$VPC"
aws ec2 delete-internet-gateway --internet-gateway-id "$IGW"
aws ec2 delete-vpc --vpc-id "$VPC"
aws iam remove-role-from-instance-profile \
  --instance-profile-name cafe-api-profile --role-name cafe-api-role
aws iam delete-instance-profile --instance-profile-name cafe-api-profile
aws iam detach-role-policy --role-name cafe-api-role \
  --policy-arn arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore
aws iam delete-role-policy --role-name cafe-api-role --policy-name cafe-api-access
aws iam delete-role --role-name cafe-api-role
aws s3 rb "s3://$PHOTOS" --force
aws ssm delete-parameter --name /cafe/shop-name
```

Tomorrow, Cost Explorer grouped by **Tag: Project** shows what the day cost, and nothing more after.

**If something fails:**

- Targets stay `unhealthy`: open a session on an instance (Session Manager) and run
  `sudo tail -n 20 /var/log/cloud-init-output.log`. A failed `aws s3 cp` there usually means the
  role or the bucket name in `api-policy.out.json` is wrong.
- `/orders` answers 500 and the log (`journalctl -u cafe-api`) shows a timeout: check `cafe-db-sg`
  admits `cafe-api-sg` on 5432.
- `/photos/latte.jpg` answers 403: the key or the bucket in the role's policy is wrong (lesson 12.3).

## Recap

- Public subnets hold only the load balancer; the API and the database sit in private subnets.
- A NAT gateway gives private instances a way out; an S3 gateway endpoint keeps S3 traffic,
  `dnf` included, off it.
- The API runs from a launch template in an Auto Scaling group, healthy targets behind an ALB.
- Credentials come from the instance role; the database password lives in Secrets Manager and
  survives rotation; plain settings come from Parameter Store.
- Security groups chain internet → ALB → API → database, and the clean-up runs in dependency order.

**You've finished Track 2.** The café's ordering app runs on AWS: compute, load balancing,
serverless, storage, databases, networking, identity and secrets. Track 3 takes it to production,
starting with containers.
