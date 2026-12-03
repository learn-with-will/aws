---
slug: lambda-functions
title: "Lambda functions"
topic: aws-lambda
kind: task
summary: "The café's nightly sales report as a Node.js 24 function: an execution role, create-function, a test invoke, its logs in CloudWatch, and a code update."
goal: "Write a Node.js handler, give it an execution role, create and invoke the function with the CLI, read its logs, and deploy a new version of the code."
requires: [aws-lambda, iam-roles, aws-cli]
api: ["aws lambda create-function", "aws lambda invoke", "aws lambda update-function-code"]
aliases: [lambda-permissions-and-execution-roles]
tags: [lambda, nodejs, execution-role, cloudwatch-logs, deployment]
related: [aws-lambda, lambda-triggers, iam-roles, cloudwatch-logs]
---
## Why you need it

> **Key idea:** a working function needs three things: **code**, an **execution role** and the **function** itself.

Lesson 8.1 explained what Lambda does. Now the café gets its first function: the **nightly sales
report**, which adds up the day's orders and writes the result to its log. Later lessons give it a
schedule (8.3) and real orders from the database (13.3); here it receives sample orders in its
event, so you can test it by hand.

Nothing in this lesson needs a server, a network or an open port.

## The handler

> **Key idea:** the **handler** receives the **event** and returns a result; `console.log` goes to the **logs**.

Lambda supports both CommonJS and ES modules for Node.js, and AWS recommends ES modules: a file
ending in `.mjs`. The handler is an exported `async` function:

```javascript
// cafe-report/index.mjs
export const handler = async (event) => {
  const orders = event.orders ?? [];
  const day = new Date().toISOString().slice(0, 10);
  const total = orders.reduce((sum, o) => sum + o.price * o.qty, 0);
  const report = { day, orders: orders.length, total: Math.round(total * 100) / 100 };
  console.log(JSON.stringify(report));
  return report;
};
```

The function's **handler setting** names the file and the export, separated by a dot:
`index.handler`. Get it wrong and every invocation fails, however good the code.

## The execution role

> **Key idea:** the role's **trust policy** names `lambda.amazonaws.com`; its permissions start with **writing logs**.

Like the café API's role in lesson 4.4, a function's **execution role** has two parts. The trust
policy lets the Lambda service assume it. For permissions, the AWS managed policy
**`AWSLambdaBasicExecutionRole`** allows exactly what every function needs first: creating its log
group and stream in **CloudWatch Logs** and writing log events. Lambda writes each function's logs to
a log group named `/aws/lambda/` followed by the function name.

The report doesn't touch any other service yet, so that's all it gets. When it later reads from a
database or a bucket, you add those permissions to this role, and nothing else.

## Try it

You need the AWS CLI signed in as your administrative user (lesson 2.5), and `zip`, which macOS,
Linux and CloudShell (lesson 2.4) include. Running this function a few times stays within Lambda's
always-free monthly amount.

**Step 1. The code.** Create a folder `cafe-report` with `index.mjs` from above, and package it:

```bash
cd cafe-report
zip report.zip index.mjs
```

**Step 2. The execution role.** Save the trust policy next to it:

```json
// cafe-report/lambda-trust-policy.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "Service": "lambda.amazonaws.com" },
      "Action": "sts:AssumeRole"
    }
  ]
}
```

```bash
export AWS_REGION=eu-west-1
ROLE_ARN=$(aws iam create-role \
  --role-name cafe-report-role \
  --assume-role-policy-document file://lambda-trust-policy.json \
  --tags Key=Project,Value=cafe \
  --query Role.Arn --output text)
aws iam attach-role-policy \
  --role-name cafe-report-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
```

**Step 3. The function.** `fileb://` uploads the file as binary:

```bash
aws lambda create-function \
  --function-name cafe-nightly-report \
  --runtime nodejs24.x \
  --handler index.handler \
  --role "$ROLE_ARN" \
  --zip-file fileb://report.zip \
  --tags Project=cafe
aws lambda wait function-active-v2 --function-name cafe-nightly-report
```

If `create-function` says the role can't be assumed, wait ten seconds and run it again: a new role
takes a moment to be usable everywhere.

**Step 4. Invoke it.** `--cli-binary-format raw-in-base64-out` lets you pass the event as plain JSON
in AWS CLI version 2. The result goes to `out.json`:

```bash
aws lambda invoke \
  --function-name cafe-nightly-report \
  --cli-binary-format raw-in-base64-out \
  --payload '{"orders":[{"item":"latte","price":3.5,"qty":2},{"item":"tea","price":2.2,"qty":1}]}' \
  out.json
cat out.json
```

The command prints `"StatusCode": 200`, and `out.json` contains the report, with today's date,
`"orders":2` and `"total":9.2`.

**Step 5. Read the logs.**

```bash
aws logs tail /aws/lambda/cafe-nightly-report --since 10m
```

You see the report line from `console.log`, between a `START` and an `END` line, and a `REPORT`
line with the duration, the billed duration and the memory used. If the log group doesn't exist
yet, wait a few seconds; Lambda creates it with the first log.

**Step 6. Change the code.** Make the report round the total to a whole number instead (`Math.round(total)`),
then package and deploy it:

```bash
zip report.zip index.mjs
aws lambda update-function-code \
  --function-name cafe-nightly-report \
  --zip-file fileb://report.zip
aws lambda wait function-updated-v2 --function-name cafe-nightly-report
```

Invoke it again as in step 4: the total is now `9`. Change it back the same way before lesson 8.3.

Keep the function and its role: lesson 8.3 runs it every night.

> **You might think:** "My function failed, so Lambda must have returned an error status."
>
> **Actually:** for a direct invoke, a `StatusCode` of 200 means Lambda ran the function. If your
> code threw an error, the response also has a `FunctionError` field, and `out.json` holds the
> error message. Always look at both, and at the logs.

## Common mistakes

- **The wrong handler setting.** `index.handler` needs a file `index.mjs` (or `index.js`) with an
  export named `handler`, at the top level of the zip, not inside a folder.
- **Zipping the folder instead of its contents.** Run `zip` inside `cafe-report`.
- **No log permissions.** Without `AWSLambdaBasicExecutionRole` or a similar policy, the function
  runs but nothing appears in CloudWatch Logs.
- **Giving the role `AdministratorAccess` "for now".** Add only the actions the code needs.
- **Testing in the console only.** A saved test event is fine, but the CLI commands show exactly
  what a deployment script will do.

## Recap

- A function needs code, an execution role and the function resource with its runtime and handler.
- `AWSLambdaBasicExecutionRole` lets a function write logs to `/aws/lambda/<function-name>`.
- `create-function` uploads a zip; `invoke` runs it; `update-function-code` deploys a change.
- Check both the invoke response and the logs: a 200 can still hide a `FunctionError`.

**You now know how to build, run and update a Lambda function.** Next, lesson 8.3 gives the report
a trigger, so it runs every night without you.
