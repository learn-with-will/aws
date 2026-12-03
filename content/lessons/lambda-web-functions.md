---
slug: lambda-web-functions
title: "Lambda web functions"
topic: aws-lambda
kind: task
summary: "The café API's own Node.js server on Lambda, with no handler: the endpoint variable, an HTTPS endpoint, revisions, and many requests per environment."
goal: "Adapt a Node.js HTTP server to AWS_LAMBDA_HTTP_ENDPOINT, deploy it as a web function, call its HTTPS endpoint, ship a new revision, and roll back."
requires: [aws-lambda, ec2-instances, memory-timeouts-and-concurrency]
api: ["aws lambda-web deploy", "update-web-function-endpoint"]
aliases: []
tags: [lambda, web-functions, http, revisions, serverless]
related: [aws-lambda, ec2-instances, compute-options, amazon-cloudfront]
---
## Why you need it

> **Key idea:** a **web function** runs your existing **HTTP server** on Lambda, with no handler to write.

Lesson 6.2 ran the café API, a small Node.js server, on an EC2 instance. That instance runs all
night when nobody orders, needs patching and has no HTTPS. Lesson 8.1 introduced **web functions**:
Lambda runs the server itself, gives it an HTTPS address, scales it with traffic and removes it when
nobody calls. This lesson deploys the same API that way, so you can compare it with the EC2
instance and with the load-balanced group from chapter 7.

## How a web function differs

> **Key idea:** your server **listens** on the address in `AWS_LAMBDA_HTTP_ENDPOINT`; Lambda sends it **requests**, not events.

An event function exports a handler. A web function is just a program that starts an HTTP server.
Lambda tells it where to listen through one environment variable, **`AWS_LAMBDA_HTTP_ENDPOINT`**, in
`host:port` form. If the server listens anywhere else, requests never reach it, and it must start
listening within 10 seconds of starting. By default, the Node.js runtime loads `index.js` at the top
of your package.

The other differences come from the documentation:

- **Many requests per environment.** One execution environment handles up to 64 requests at once
  by default (you can set 1 to 128). Node.js serves them on one event loop, so don't keep
  per-request data in global variables.
- **HTTPS only**, on port 443. Lambda handles TLS; your server speaks plain HTTP inside.
- **Time per request:** 30 seconds by default, up to 900 seconds.
- **Runtimes:** `nodejs24.x` and `nodejs26.x`, with Python in preview.

## Revisions and endpoints

> **Key idea:** a **revision** is a frozen copy of code and settings; an **endpoint** routes traffic to one or two revisions.

A web function has two kinds of child resource:

- A **revision** is an immutable snapshot of your code and configuration. Every deployment creates
  a new one, so the old ones stay available for a rollback.
- An **endpoint** is an HTTPS address with its own settings: who may call it, how far it may scale,
  and which revision gets the traffic. With **`LatestRevision`** mode it always serves the newest
  active revision; with **`Disabled`** you set **revision weights** yourself, such as 90 % to the old
  revision and 10 % to the new one.

```sequence
@steps
actor c: Customer | phone @neutral
actor p: Endpoint | dev, HTTPS @primary
actor e: Environment | revision 2 @green
c -> p: GET /menu
note p: LatestRevision: revision 2
p -> e: plain HTTP to host:port
e -> p: 200 JSON menu
p -> c: response over HTTPS
```

An endpoint's **authentication type** is either **`ApplicationManaged`**, where Lambda passes every
request to your app, or **`IamAuth`**, where callers must sign requests with AWS credentials. The
café's public menu uses the first.

## Where web functions run

> **Key idea:** web functions are **new** and not in every Region; **eu-west-1** is one of them.

Web functions launched in October 2026. AWS's launch announcement listed five Regions, among them
`eu-west-1`, the course Region. If you use another Region, check that it's offered there before
you start. You also need an AWS CLI release with the `aws lambda-web` commands: run
`aws lambda-web help`, and update the CLI if it's missing.

## Try it

You need the AWS CLI signed in as your administrative user. While nobody calls it, the web function
scales to zero. You pay for requests, active CPU time and memory while environments exist.

**Step 1. The server.** In a new folder `cafe-web`, save the café API with two changes from lesson
6.2: it listens where Lambda tells it, and it answers `/health`:

```javascript
// cafe-web/index.js
const http = require("node:http");
const menu = [{ id: "latte", name: "Latte", price: 3.5 }, { id: "tea", name: "Tea", price: 2.2 }];
const [host, port] = (process.env.AWS_LAMBDA_HTTP_ENDPOINT || "localhost:3000").split(":");

http.createServer((req, res) => {
  if (req.method === "GET" && req.url === "/health") {
    res.writeHead(200, { "content-type": "text/plain" });
    return res.end("ok");
  }
  const ok = req.method === "GET" && req.url === "/menu";
  res.writeHead(ok ? 200 : 404, { "content-type": "application/json" });
  res.end(ok ? JSON.stringify({ shop: "Corner Café", items: menu }) : "{}");
}).listen(Number(port), host, () => console.log(`Listening on ${host}:${port}`));
```

On your own computer the variable isn't set, so `node index.js` listens on `localhost:3000`, and
`curl localhost:3000/menu` returns the menu. Stop it with Ctrl+C.

**Step 2. Deploy.** `deploy` zips the folder, uploads it, and creates the web function, its first
revision and an endpoint named `dev`. `--create` confirms that without a prompt:

```bash
export AWS_REGION=eu-west-1
cd cafe-web
aws lambda-web deploy \
  --name cafe-api-web \
  --code . \
  --create \
  --tags Project=cafe
```

The first time, it also creates an execution role, `awscli-lambdaweb-cafe-api-web`, that may write
logs, and a bucket for your code whose name ends in your account ID, the Region and `-an` (lesson
9.2 explains that ending). When the endpoint is active, the command prints its URL, which looks
like `https://….lambda-web.eu-west-1.on.aws`.

**Step 3. Call it.**

```bash
URL=https://paste-your-endpoint-domain-here
curl "$URL/menu"
curl -i "$URL/health"
```

The menu arrives as JSON over HTTPS. `-i` shows the response headers, including a
`lambda-web-request-id` that Lambda adds so you can find the request in the logs:

```bash
aws logs tail /aws/lambda/web/cafe-api-web --since 10m
```

**Step 4. A new revision.** Add a scone to `menu` in `index.js`, then deploy again:

```bash
aws lambda-web deploy --name cafe-api-web --code .
aws lambda-web list-web-function-revisions --function-name cafe-api-web
```

The endpoint uses `LatestRevision`, so once the new revision is active, `curl "$URL/menu"` shows
three items at the same address. The list shows both revisions, each with its `revisionId`.

**Step 5. Roll back.** Put the endpoint back on the first revision: copy its `revisionId` from the
list. This also switches the endpoint to `Disabled`, so the next deployment doesn't take over until
you say so:

```bash
aws lambda-web update-web-function-endpoint \
  --function-name cafe-api-web \
  --endpoint-name dev \
  --auto-deployment-mode Disabled \
  --revision-weights '[{"revisionId": "REVISION_ID", "weight": 100}]'
aws lambda-web wait web-function-endpoint-updated \
  --function-name cafe-api-web --endpoint-name dev
```

`curl "$URL/menu"` shows two items again.

**Step 6. Clean up.**

```bash
aws lambda-web delete-web-function --function-name cafe-api-web
```

This deletes the endpoints and revisions. The execution role, the code packages in the bucket and
the log groups stay; delete them in the IAM, S3 and CloudWatch consoles if you won't deploy again.

> **You might think:** "The endpoint is Active, so my app works."
>
> **Actually:** AWS's docs warn that Lambda doesn't check that your server starts listening. A
> revision and its endpoint can be Active while every request fails. Always send a test request
> after a deployment, and read the logs.

## Common mistakes

- **Listening on a fixed port.** `listen(80)` from lesson 6.2 doesn't work here; use the variable.
- **Global variables for request data.** Up to 64 requests share one process by default.
- **Expecting plain HTTP.** Endpoints serve HTTPS only.
- **Using it for queue or file events.** That's what event functions are for (lessons 8.2 and 8.3).
- **Forgetting what `deploy` leaves behind.** Deleting the function keeps its role, packages and
  logs.

## Recap

- A web function runs your own HTTP server; it must listen on `AWS_LAMBDA_HTTP_ENDPOINT`.
- Each environment serves many requests at once; endpoints are HTTPS only.
- Revisions are immutable snapshots; endpoints route to the latest one or by weights, which makes
  rollbacks a routing change.
- Web functions are available in `eu-west-1` but not yet everywhere.

**You now know three ways to run the café API: an instance, a load-balanced group and a web
function.** Next, chapter 9 turns to storage, starting with lesson 9.1: the kinds of storage
AWS offers.
