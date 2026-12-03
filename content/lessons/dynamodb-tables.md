---
slug: dynamodb-tables
title: "DynamoDB tables"
topic: amazon-dynamodb
kind: task
summary: "Build the café's loyalty table: create it, add cards and visits, get and query items, find a card by e-mail, refuse an early free coffee, and expire old visits."
goal: "Create a DynamoDB table with a sort key and a GSI, write, read and query items with the CLI, use a condition expression, and turn on TTL, locally or on AWS."
requires: [amazon-dynamodb, aws-cli]
api: ["aws dynamodb create-table", "aws dynamodb query", "aws dynamodb update-item"]
aliases: []
tags: [dynamodb, cli, gsi, ttl, condition-expressions]
related: [amazon-dynamodb, aws-cli, lambda-functions, amazon-sqs]
---
## Why you need it

> **Key idea:** DynamoDB's ideas only click when you **write an item** and **ask for it back**.

Lesson 15.1 designed `cafe-loyalty` on paper: partition key `customerId`, sort key `entry`, a
`card` item with the stamps and visit items named `visit#` plus a time. This lesson builds it and
answers each of the till's questions with one command. The same commands work against DynamoDB in
your account and against **DynamoDB local**, a copy of DynamoDB that runs on your computer for free.

## Expressions in brief

> **Key idea:** DynamoDB commands describe changes and conditions with small **expressions** and **placeholders**.

DynamoDB's API doesn't take SQL. Instead, commands take short **expressions** with placeholders that
start with a colon:

- A **key condition expression** picks items in a query: `customerId = :c AND begins_with(entry, :v)`.
- An **update expression** says how to change an item: `ADD stamps :one`.
- A **condition expression** makes a write happen only if something is true: `stamps >= :ten`.

The values for the placeholders go in `--expression-attribute-values`, each with its type: `S` for
a string, `N` for a number (written as a string in JSON). That's why items look like
`{"stamps":{"N":"7"}}`: the CLI shows DynamoDB's typed JSON.

## Try it

You need the AWS CLI, Bash, and **Java 17 or newer** for DynamoDB local. **Cost:** nothing locally.
On AWS, an on-demand table this small costs a few cents at most.

**Step 1. Start DynamoDB local.** Download it from the DynamoDB Developer Guide page "Deploying
DynamoDB locally on your computer", extract it, and in that folder run:

```bash
java -Djava.library.path=./DynamoDBLocal_lib -jar DynamoDBLocal.jar -inMemory
```

It listens on port 8000 and keeps data in memory until you stop it. In a **second terminal**, point
the CLI's DynamoDB commands at it:

```bash
export AWS_REGION=eu-west-1
export AWS_ENDPOINT_URL_DYNAMODB=http://localhost:8000
```

`AWS_ENDPOINT_URL_DYNAMODB` changes only DynamoDB's endpoint. To work against AWS instead, skip
both steps above (`unset AWS_ENDPOINT_URL_DYNAMODB`) and add `--tags Key=Project,Value=cafe` to
step 2; DynamoDB local doesn't support tags.

**Step 2. The table and its e-mail index.**

```bash
aws dynamodb create-table --table-name cafe-loyalty \
  --attribute-definitions AttributeName=customerId,AttributeType=S \
    AttributeName=entry,AttributeType=S AttributeName=email,AttributeType=S \
  --key-schema AttributeName=customerId,KeyType=HASH AttributeName=entry,KeyType=RANGE \
  --global-secondary-indexes \
    'IndexName=email-index,KeySchema=[{AttributeName=email,KeyType=HASH}],Projection={ProjectionType=KEYS_ONLY}' \
  --billing-mode PAY_PER_REQUEST
aws dynamodb wait table-exists --table-name cafe-loyalty
```

Only key attributes are declared; `stamps`, `drink` and the rest need no definition. `HASH` is the
API's name for the partition key, `RANGE` for the sort key.

**Step 3. A new card.** The condition stops the till from overwriting an existing card:

```bash
aws dynamodb put-item --table-name cafe-loyalty \
  --item '{"customerId":{"S":"c-1042"},"entry":{"S":"card"},
           "email":{"S":"sam@example.com"},"stamps":{"N":"0"}}' \
  --condition-expression "attribute_not_exists(customerId)"
```

Run it twice: the second time fails with `ConditionalCheckFailedException` and the message
`The conditional request failed`.

**Step 4. A visit and a stamp.** A small function records a visit, with `expiresAt` one year ahead
in seconds since 1970, and adds one stamp to the card:

```bash
visit() {
  local now exp
  now=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  exp=$(( $(date +%s) + 365 * 86400 ))
  aws dynamodb put-item --table-name cafe-loyalty --item "$(printf \
    '{"customerId":{"S":"%s"},"entry":{"S":"visit#%s"},"drink":{"S":"%s"},"expiresAt":{"N":"%s"}}' \
    "$1" "$now" "$2" "$exp")"
  aws dynamodb update-item --table-name cafe-loyalty \
    --key "{\"customerId\":{\"S\":\"$1\"},\"entry\":{\"S\":\"card\"}}" \
    --update-expression "ADD stamps :one" \
    --expression-attribute-values '{":one":{"N":"1"}}' \
    --return-values UPDATED_NEW --query Attributes.stamps.N --output text
}
visit c-1042 latte
sleep 1
visit c-1042 "flat white"
```

It prints `1`, then `2`: `ADD` increases the number in one request, so two tills adding stamps at
once can't lose one.

**Step 5. Read the card, then the visits, newest first.**

```bash
aws dynamodb get-item --table-name cafe-loyalty \
  --key '{"customerId":{"S":"c-1042"},"entry":{"S":"card"}}' \
  --query 'Item.stamps.N' --output text
aws dynamodb query --table-name cafe-loyalty \
  --key-condition-expression "customerId = :c AND begins_with(entry, :v)" \
  --expression-attribute-values '{":c":{"S":"c-1042"},":v":{"S":"visit#"}}' \
  --no-scan-index-forward \
  --query 'Items[].[entry.S,drink.S]' --output text
```

The card shows `2`. The query lists both visits, the flat white first: `--no-scan-index-forward`
reverses the sort key order.

**Step 6. Find a card by e-mail.** The query goes to the index instead of the table:

```bash
aws dynamodb query --table-name cafe-loyalty --index-name email-index \
  --key-condition-expression "email = :e" \
  --expression-attribute-values '{":e":{"S":"sam@example.com"}}' \
  --query 'Items[0].customerId.S' --output text
```

It prints `c-1042`. Visit items have no `email`, so they never appear in the index: a **sparse
index**, small and cheap.

**Step 7. A free coffee, but not too early.** Redeeming takes ten stamps, only if there are ten:

```bash
aws dynamodb update-item --table-name cafe-loyalty \
  --key '{"customerId":{"S":"c-1042"},"entry":{"S":"card"}}' \
  --update-expression "SET stamps = stamps - :ten" \
  --condition-expression "stamps >= :ten" \
  --expression-attribute-values '{":ten":{"N":"10"}}'
```

With two stamps it fails with `The conditional request failed`, and the card is unchanged. The check
and the change happen as one step, so no second request can slip in between.

**Step 8. Expire old visits.**

```bash
aws dynamodb update-time-to-live --table-name cafe-loyalty \
  --time-to-live-specification Enabled=true,AttributeName=expiresAt
```

With **TTL** (time to live) on, DynamoDB deletes items whose `expiresAt` has passed, typically
within a few days, without using write capacity. Cards have no `expiresAt`, so they stay.

**Step 9. Clean up.** Delete the table, then stop DynamoDB local with Ctrl+C:

```bash
aws dynamodb delete-table --table-name cafe-loyalty
unset AWS_ENDPOINT_URL_DYNAMODB
```

> **You might think:** "To count a customer's visits, scan the table and filter by customer."
>
> **Actually:** a scan reads every item in the table and then filters. A query on the partition key
> reads only that customer's items. Use scans for rare jobs such as exports, not for the till.

## Common mistakes

- **Declaring every attribute.** `--attribute-definitions` describes the key schema: only the
  attributes used in the table's or an index's keys.
- **Read, add one, write back.** Two tills overwrite each other; use `ADD` or a condition.
- **TTL in milliseconds.** The attribute must be a Number of **seconds** since 1970.
- **Expecting TTL to delete on the second.** Expired items can linger for days; filter them out
  if it matters.
- **Running against AWS by accident.** Check `AWS_ENDPOINT_URL_DYNAMODB` before you create tables.

## Recap

- `create-table` declares only the keys and indexes; items can carry any other attributes.
- `put-item`, `update-item`, `get-item` and `query` cover the till's questions; queries need the
  partition key.
- A global secondary index answers questions by another key, such as `email`.
- Condition expressions make writes safe when several tills work at once.
- TTL deletes expired items for free, within days.

**You now know how to build and use a DynamoDB table.** Next, chapter 16 lets the café's parts
talk without waiting: lesson 16.1 introduces loose coupling.
