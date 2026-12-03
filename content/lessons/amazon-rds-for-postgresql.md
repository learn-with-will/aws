---
slug: amazon-rds-for-postgresql
title: "Amazon RDS for PostgreSQL"
topic: relational-databases
kind: task
summary: "Create the café's PostgreSQL database on RDS: a free-plan class, a password RDS keeps in Secrets Manager, no public access, and only the API let in."
goal: "Create a private RDS for PostgreSQL DB instance with the CLI, admit only the API's security group, connect over verified TLS, and configure the API."
requires: [databases-on-aws, ec2-instances, aws-cli]
api: ["aws rds create-db-instance", "aws rds describe-db-instances", "aws secretsmanager get-secret-value"]
aliases: [amazon-rds-architecture]
tags: [rds, postgresql, databases, security-groups, tls, secrets-manager]
related: [rds-availability-and-backups, security-groups-and-network-acls, secrets-manager-and-parameter-store, databases-on-aws]
---
## Why you need it

> **Key idea:** a **DB instance** is a database server that RDS runs; you choose its **size**, **storage** and **who can reach it**.

Lesson 10.1 chose RDS for PostgreSQL for the café's orders. This lesson creates the database,
`cafe-db`, and connects to it from the café API's instance. Three decisions matter more than the
rest: the database must not be reachable from the internet, only the API may connect, and nobody
types or stores the admin password by hand.

## The settings that matter

> **Key idea:** a DB instance is an **engine**, a **DB instance class** and **storage**, placed in a **VPC** behind a **security group**.

`aws rds create-db-instance` has dozens of options. These are the ones the café sets:

| Setting | Value | Why |
|---|---|---|
| Engine | `postgres` `18` | A major version only: RDS picks a recent minor version |
| DB instance class | `db.t4g.micro` | Small, and on the free plan |
| Storage | 20 GiB of `gp3` | The smallest size allowed |
| Encrypted | Yes | The CLI's default is no |
| Public access | No | See below |
| Backups | 7 days | The CLI's default is 1 day (lesson 10.3) |

A DB instance always lives in a VPC, the network lesson 11.1 explains. Without a **DB subnet
group** (a list of subnets RDS may use), RDS uses your default VPC, like the instance in lesson 6.2.
Lesson 11.3 creates `cafe-db-subnets` with private subnets for the final project.

Public access needs care. The CLI reference says that when you don't name a DB subnet group, a
non-Aurora DB instance is **publicly accessible by default**: its name resolves to a public IP
address. Pass `--no-publicly-accessible`, and the name resolves only to a private address inside
the VPC.

## The password

> **Key idea:** with `--manage-master-user-password`, **RDS generates** the admin password and keeps it in **Secrets Manager**.

Every DB instance has a **master user**, the first database user with full rights. Instead of
choosing its password yourself, let RDS create it and store it as a **secret** in **AWS Secrets
Manager**. RDS's docs say it rotates the secret every seven days by default, and deletes it when
the DB instance is deleted. A program with permission to read the secret gets the current password;
lesson 13.1 gives the API that permission. Secrets Manager charges for each secret.

## Encrypted connections

> **Key idea:** RDS for PostgreSQL **requires TLS** by default; **verify-full** also checks you reached the real server.

For PostgreSQL 15 and later, the RDS parameter `rds.force_ssl` is on by default, so connections
without TLS are refused. Encryption alone doesn't prove *who* answered, though. With
`sslmode=verify-full`, the client checks the server's certificate against AWS's **certificate
bundle** and checks that the name matches. RDS publishes a bundle per Region; the café uses
`eu-west-1-bundle.pem`.

The API connects the same way. Its `db.js` uses the `pg` package, which reads `PGHOST`,
`PGDATABASE`, `PGUSER` and `PGPASSWORD` from the environment:

```javascript
// cafe-api/db.js
const fs = require("node:fs");
const { Pool } = require("pg");

// The bundle lets TLS check that the server really is the café's RDS instance.
const pool = new Pool({
  max: 5,
  ssl: { ca: fs.readFileSync("/opt/cafe-api/eu-west-1-bundle.pem", "utf8") },
});

async function listOrders() {
  const { rows } = await pool.query("SELECT id, item, qty, table_no FROM orders ORDER BY id");
  return rows;
}

async function addOrder({ item, qty, table }) {
  const { rows } = await pool.query(
    "INSERT INTO orders (item, qty, table_no) VALUES ($1, $2, $3) RETURNING id",
    [item, qty, table]);
  return rows[0].id;
}

module.exports = { listOrders, addOrder };
```

The `$1`, `$2`, `$3` placeholders send values separately from the SQL, so an order can't inject
SQL. Lesson 13.3 deploys this code; lesson 13.1 replaces `PGPASSWORD` with reading the secret.

## Try it

You need the AWS CLI signed in as your administrative user, and the café API instance from lesson
6.2 running again: repeat its steps 1 and 2 in the same terminal, so `$SG` and `$ID` are set.
**Cost:** `db.t4g.micro` and 20 GiB of storage come out of the free plan's credits, and the secret
is charged too. Step 6 deletes everything.

**Step 1. A security group that lets in only the API.** Instead of an address range, the rule's
source is the API's security group, `$SG`:

```bash
export AWS_REGION=eu-west-1
DBSG=$(aws ec2 create-security-group \
  --group-name cafe-db-sg \
  --description "Cafe database: PostgreSQL from the API only" \
  --tag-specifications 'ResourceType=security-group,Tags=[{Key=Project,Value=cafe}]' \
  --query GroupId --output text)
aws ec2 authorize-security-group-ingress \
  --group-id "$DBSG" --protocol tcp --port 5432 --source-group "$SG"
```

**Step 2. Create the DB instance.** First check which PostgreSQL versions the class offers in your
Region; AWS's support tables lag behind new releases, but this list doesn't:

```bash
aws rds describe-orderable-db-instance-options \
  --engine postgres --db-instance-class db.t4g.micro \
  --query 'OrderableDBInstanceOptions[].EngineVersion' --output text
```

If no `18.x` version is listed, use `17` below. Creating the instance takes several minutes; the
waiter returns when it's ready:

```bash
aws rds create-db-instance \
  --db-instance-identifier cafe-db \
  --engine postgres --engine-version 18 \
  --db-instance-class db.t4g.micro \
  --allocated-storage 20 --storage-type gp3 --storage-encrypted \
  --db-name cafe \
  --master-username cafe_admin --manage-master-user-password \
  --vpc-security-group-ids "$DBSG" \
  --no-publicly-accessible \
  --backup-retention-period 7 \
  --tags Key=Project,Value=cafe
aws rds wait db-instance-available --db-instance-identifier cafe-db
```

`--db-name cafe` creates the café's database next to the built-in `postgres` database.

**Step 3. The endpoint and the password.**

```bash
DBHOST=$(aws rds describe-db-instances --db-instance-identifier cafe-db \
  --query 'DBInstances[0].Endpoint.Address' --output text)
SECRET=$(aws rds describe-db-instances --db-instance-identifier cafe-db \
  --query 'DBInstances[0].MasterUserSecret.SecretArn' --output text)
echo "$DBHOST"
aws secretsmanager get-secret-value --secret-id "$SECRET" \
  --query SecretString --output text
```

The endpoint has this shape, with a random part in the middle:

```text
cafe-db.<random>.eu-west-1.rds.amazonaws.com
```

The secret is a short JSON document that holds the password; copy the password for step 4.

**Step 4. Connect from the API's instance.** Your own computer can't reach the database: it isn't
public, and its security group admits only `cafe-api-sg`. The instance can. The last three lines
run on the instance; put your endpoint in place of `<endpoint>`, and paste the password when
`psql` asks:

```bash
aws ec2-instance-connect ssh --instance-id "$ID"
sudo dnf install -y postgresql18
curl -sO https://truststore.pki.rds.amazonaws.com/eu-west-1/eu-west-1-bundle.pem
psql "host=<endpoint> dbname=cafe user=cafe_admin sslmode=verify-full sslrootcert=eu-west-1-bundle.pem"
```

**Step 5. Create the orders table.** At the `cafe=>` prompt:

```sql
CREATE TABLE orders (
  id serial PRIMARY KEY,
  item text NOT NULL,
  qty int NOT NULL CHECK (qty > 0),
  table_no int,
  placed_at timestamptz NOT NULL DEFAULT now()
);
INSERT INTO orders (item, qty, table_no) VALUES ('latte', 2, 4), ('tea', 1, 7);
SELECT id, item, qty, table_no FROM orders;
SELECT ssl, version FROM pg_stat_ssl WHERE pid = pg_backend_pid();
```

The first query lists the two orders; the second shows `t` for `ssl` and the TLS version. Leave
with `\q`, then `exit` to close the SSH session.

**Step 6. Delete it.** Without a final snapshot, the data is gone; that's fine for practice:

```bash
aws rds delete-db-instance --db-instance-identifier cafe-db \
  --skip-final-snapshot --delete-automated-backups
aws rds wait db-instance-deleted --db-instance-identifier cafe-db
aws ec2 delete-security-group --group-id "$DBSG"
```

Then terminate the instance and delete `cafe-api-sg` as in lesson 6.2's step 6. The managed secret
is deleted with the DB instance.

## Common mistakes

- **Leaving out `--no-publicly-accessible`.** In the default VPC, the CLI's default makes the
  database's name resolve to a public address.
- **Opening port 5432 to `0.0.0.0/0` "to test".** Let in the API's security group, nothing else.
- **`sslmode=require` and calling it secure.** It encrypts but doesn't check the server; use
  `verify-full` with the bundle.
- **Copying the password into code or user data.** It rotates every seven days; read it from
  Secrets Manager (lesson 13.1).
- **Forgetting major-version support.** When a PostgreSQL major version reaches the end of RDS
  standard support, RDS enrolls the instance in **Extended Support**, which is charged. Upgrade
  before then.

## Recap

- A DB instance is an engine and version, a DB instance class and storage, in a VPC behind a
  security group.
- Pass `--no-publicly-accessible`, and let in only the API's security group on port 5432.
- `--manage-master-user-password` puts a generated, rotated password in Secrets Manager.
- RDS for PostgreSQL requires TLS by default; `verify-full` with the Region's bundle also checks
  the server.
- The API reads its connection settings from the environment, never from the code.

**You now know how to give the café a private, managed PostgreSQL database.** Next, lesson 10.3
makes it survive a failed zone and a mistaken delete.
