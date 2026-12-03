---
slug: secrets-manager-and-parameter-store
title: "Secrets Manager and Parameter Store"
topic: secrets-and-configuration
kind: task
summary: "Passwords and settings out of the code: the database password RDS keeps in Secrets Manager, its rotation, and plain settings in Parameter Store."
goal: "Explain the secret RDS manages and its rotation, read a secret from code, version a secret, store settings in Parameter Store, and choose between the two."
requires: [amazon-rds-for-postgresql, roles-for-ec2]
api: ["aws secretsmanager create-secret", "aws rds modify-db-instance", "aws ssm put-parameter"]
aliases: [secrets-manager-vs-parameter-store]
tags: [secrets-manager, parameter-store, secrets, configuration, rotation]
related: [amazon-rds-for-postgresql, roles-for-ec2, a-leaked-access-key, project-ordering-app]
---
## Why you need it

> **Key idea:** a password in the code is a password **everyone with the code** has.

The café API needs two kinds of setting. Some are **secrets**, such as the database password: whoever
has it can read every order. Others are just **configuration**, such as the shop's name or the
bucket for photos. Neither belongs in the code, and secrets don't belong in files on the server
either, where lesson 13.2's leak begins.

AWS has two services for this. **AWS Secrets Manager** stores, encrypts and rotates secrets.
**Parameter Store**, a part of AWS Systems Manager, stores configuration, encrypted or not. The API
reads both at start-up with its role, so nothing secret is written anywhere.

## The password RDS keeps for you

> **Key idea:** with `--manage-master-user-password`, **RDS** creates the password, stores it in **Secrets Manager** and **rotates** it.

Lesson 10.2 created `cafe-db` with `--manage-master-user-password`. Nobody typed a password: RDS
generated one and keeps it in a **managed secret**, one that a service creates and manages for
you. Managed secrets have a name that starts with the service's ID, so this one starts with `rds!`.

- Its value is JSON with the user name and password.
- It's encrypted with the AWS managed key `aws/secretsmanager` unless you chose your own KMS key.
- RDS **rotates** it every seven days by default: it creates a new password, stores it as a new
  version of the secret and changes it in the database.
- Deleting the DB instance deletes the secret too.

You find the secret through the database, not by name:

```bash
SECRET=$(aws rds describe-db-instances \
  --db-instance-identifier cafe-db \
  --query 'DBInstances[0].MasterUserSecret.SecretArn' --output text)
```

## Versions and rotation

> **Key idea:** the API reads the version labelled **`AWSCURRENT`**, and re-reads it after a **rotation**.

Each value of a secret is a **version**; labels mark which is which. `AWSCURRENT` is the one to use,
and `AWSPREVIOUS` the one before. Code that asks for a secret without naming a version gets
`AWSCURRENT`.

Rotation means the password changes while the API is running. Connections already open keep
working, but a new connection with the old password fails. So the API reads the secret when it
first connects, and reads it again when the database rejects its password; PostgreSQL reports that
with the error code `28P01`. Lesson 10.2's `db.js` took `PGPASSWORD` from the environment; this
version takes the password from the secret instead:

```javascript
// cafe-api/db.js
const fs = require("node:fs");
const { Pool } = require("pg");
const { SecretsManagerClient, GetSecretValueCommand } = require("@aws-sdk/client-secrets-manager");

const sm = new SecretsManagerClient({});
let pool;
async function connect() {
  const s = await sm.send(new GetSecretValueCommand({ SecretId: process.env.DB_SECRET_ARN }));
  const { username, password } = JSON.parse(s.SecretString);
  pool = new Pool({ user: username, password, max: 5,
    ssl: { ca: fs.readFileSync("/opt/cafe-api/eu-west-1-bundle.pem", "utf8") } });
  await pool.query(`CREATE TABLE IF NOT EXISTS orders (id serial PRIMARY KEY, item text NOT NULL,
    qty int NOT NULL CHECK (qty > 0), table_no int, placed_at timestamptz NOT NULL DEFAULT now())`);
}

async function query(sql, values) {
  if (!pool) await connect();
  try { return await pool.query(sql, values); } catch (err) {
    if (err.code !== "28P01") throw err; // password rejected: re-read the secret
    await pool.end(); await connect();
    return pool.query(sql, values);
  }
}
module.exports = { query };
```

`pg` still takes the host and database name from `PGHOST` and `PGDATABASE`, which aren't secret. The
role needs `secretsmanager:GetSecretValue` on that one secret, nothing more. Lesson 13.3 deploys
this file.

To rotate right away instead of waiting for the schedule, you modify the DB instance; RDS creates
the new password, stores it as a new version and sets it in the database:

```bash
aws rds modify-db-instance --db-instance-identifier cafe-db \
  --rotate-master-user-password --apply-immediately
```

## Parameter Store

> **Key idea:** **parameters** hold settings by **path**; **SecureString** ones are encrypted with KMS.

A **parameter** has a name, which can be a path such as `/cafe/shop-name`, and a type:

- `String`: plain text, such as the shop's name.
- `StringList`: a comma-separated list.
- `SecureString`: encrypted with an AWS KMS key; without one named, Parameter Store uses the AWS
  managed key `aws/ssm`. Readers pass `--with-decryption` to see the value.

**Standard** parameters cost nothing extra: up to 10,000 per account and Region, each up to 4 KB.
**Advanced** parameters hold up to 8 KB and add features such as expiry policies, and they're
charged. Paths let one call read a whole group, such as everything under `/cafe/`.

## Which one when

> **Key idea:** **secrets that rotate** go to Secrets Manager; **settings** go to Parameter Store.

| | Secrets Manager | Parameter Store |
|---|---|---|
| Made for | Passwords, API keys | Settings, and small secrets |
| Rotation | Built in | None |
| Encrypted | Always, with KMS | Only SecureString |
| Cost | Per secret and per call | Standard: no extra charge |

The café uses both: the database password stays where RDS put it, and `SHOP_NAME` goes to Parameter
Store. A secret can also be read *through* Parameter Store with a name starting
`/aws/reference/secretsmanager/`, for tools that only know Parameter Store.

> **You might think:** "A SecureString is as good as Secrets Manager, and free."
>
> **Actually:** it's encrypted, but nothing ever changes it. A password nobody rotates stays valid
> for as long as it's leaked. For credentials, rotation is the point.

## Try it

You need the AWS CLI signed in as your administrative user. Lesson 13.3 uses the database's managed
secret; here you practise with a secret of your own, the card-payment provider's test key. A secret
is charged by the month, prorated, so step 4 deletes it.

**Step 1. Create and read a secret.**

```bash
export AWS_REGION=eu-west-1
aws secretsmanager create-secret --name cafe/payments-api-key \
  --description "Card payments: test API key" \
  --secret-string '{"apiKey":"test_51abc"}' --tags Key=Project,Value=cafe
aws secretsmanager get-secret-value --secret-id cafe/payments-api-key \
  --query SecretString --output text
```

**Step 2. A new version.** Rotating by hand means storing a new value:

```bash
aws secretsmanager put-secret-value --secret-id cafe/payments-api-key \
  --secret-string '{"apiKey":"test_52def"}'
aws secretsmanager list-secret-version-ids --secret-id cafe/payments-api-key \
  --query 'Versions[].VersionStages' --output text
```

It lists `AWSCURRENT` and `AWSPREVIOUS`: the old key is now the previous version, and
`get-secret-value` returns the new one.

**Step 3. A setting and a SecureString.**

```bash
aws ssm put-parameter --name /cafe/shop-name \
  --type String --value "Corner Café" --overwrite
aws ssm put-parameter --name /cafe/wifi-password \
  --type SecureString --value "latte-art-2026"
aws ssm get-parameters-by-path --path /cafe --with-decryption \
  --query 'Parameters[].[Name,Type,Value]' --output table
```

Run the last command without `--with-decryption`: the SecureString's value is unreadable
ciphertext.

**Step 4. Clean up.** Secrets Manager doesn't delete at once: it schedules the deletion after a
recovery window of 7 to 30 days, and charges nothing for a secret waiting to be deleted. Keep
`/cafe/shop-name` for lesson 13.3:

```bash
aws secretsmanager delete-secret --secret-id cafe/payments-api-key \
  --recovery-window-in-days 7
aws ssm delete-parameter --name /cafe/wifi-password
```

## Common mistakes

- **Secrets in user data or environment files.** AWS warns that user data isn't protected: any
  software on the instance can read it. Read secrets at start-up with the role.
- **Reading the secret once, forever.** After a rotation, new connections fail. Re-read on `28P01`.
- **Plain `String` parameters for passwords.** Use `SecureString`, or Secrets Manager.
- **`secretsmanager:GetSecretValue` on `*`.** Name the one secret's ARN.

## Recap

- Secrets Manager stores and rotates secrets; RDS creates a managed secret (`rds!…`) when you use
  `--manage-master-user-password` and rotates it every seven days by default.
- Code reads `AWSCURRENT` with the SDK and its role, and reads again after a rotation.
- Parameter Store holds settings by path; `SecureString` values are encrypted with KMS.
- Standard parameters cost nothing extra; secrets are charged.
- Rotating credentials go to Secrets Manager; plain settings to Parameter Store.

**You now know where the café's passwords and settings live.** Next, lesson 13.2 deals with the
secret that escaped anyway: an access key pushed to GitHub.
