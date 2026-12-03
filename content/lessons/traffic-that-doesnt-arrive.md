---
slug: traffic-that-doesnt-arrive
title: "Traffic that doesn't arrive"
topic: amazon-vpc
kind: troubleshoot
summary: "The API can't reach the database and the connection just hangs. Find the blocking rule with Reachability Analyzer, confirm it in VPC Flow Logs, and fix it."
goal: "Diagnose blocked traffic in a VPC with Reachability Analyzer and VPC Flow Logs, read a REJECT record, and fix security-group, network ACL and route causes."
requires: [security-groups-and-network-acls, iam-roles]
api: ["aws ec2 create-network-insights-path", "aws ec2 create-flow-logs", "aws logs filter-log-events"]
aliases: [vpc-flow-logs-and-troubleshooting]
tags: [vpc, troubleshooting, reachability-analyzer, flow-logs, security-groups]
related: [security-groups-and-network-acls, route-tables-and-gateways, access-denied, cloudwatch-logs]
---
## What you see

> **Key idea:** the connection **times out**: no error from the database, no answer at all.

The café builds its final network (lesson 13.3): API instances in `cafe-private-a` and
`cafe-private-b`, `cafe-db` in the same private subnets. The API starts, but every order fails,
and its log shows:

```text
Error: connect ETIMEDOUT 10.0.12.40:5432
```

On one of the API instances, a quick test of the database port hangs for five seconds, then gives
up:

```bash
timeout 5 bash -c "</dev/tcp/$DBHOST/5432" && echo open || echo blocked
```

A **timeout** is the sign of traffic dropped on the way. Security groups and network ACLs drop
packets silently. If the packets arrived and nothing listened, the answer would be an immediate
"connection refused"; if the password were wrong, PostgreSQL itself would say so.

## Why it happens

> **Key idea:** a packet must pass the **route**, the **network ACLs** on both subnets, and the destination's **security group**. Any one can drop it.

From the API instance to the database, the packet passes:

1. The API's **security group**, outbound (new groups allow all outbound).
2. The source subnet's **network ACL**, outbound.
3. A **route** to the destination (inside the VPC, the local route).
4. The database subnet's **network ACL**, inbound, and later the response back out.
5. `cafe-db-sg`, inbound.

In this case, someone wrote the database rule with an address range instead of a security group:
`5432 from 10.0.1.0/24`, "the app subnet". But `10.0.1.0/24` is `cafe-public-a`, where the load
balancer lives. The API instances have addresses in `10.0.11.0/24` and `10.0.12.0/24`, so no rule
matches them.

The same symptom has a few other common causes:

- **The wrong security group.** `cafe-db` was created with the VPC's default security group
  instead of `cafe-db-sg`.
- **A network ACL.** A custom network ACL on the private subnets allows 5432 in but not the
  ephemeral ports out (lesson 11.3), so responses never return.
- **No route.** The database is in another VPC (the default VPC from lesson 10.2), which the local
  route doesn't cover; or the API calls an AWS service outside the VPC, such as Secrets Manager,
  with no NAT gateway or endpoint (lesson 11.5).

## How to fix it

> **Key idea:** ask AWS **which component** blocks the path, then confirm with **flow log** records.

**Step 1. Analyze the path with Reachability Analyzer.** It builds a model of your network
configuration and checks whether a path exists; it doesn't send any packets. Each analysis is
charged. The destination is the database's network interface:

```bash
DB_ENI=$(aws ec2 describe-network-interfaces \
  --filters "Name=group-id,Values=$DB_SG" \
  --query 'NetworkInterfaces[0].NetworkInterfaceId' --output text)
NIP=$(aws ec2 create-network-insights-path --source "$API_ID" \
  --destination "$DB_ENI" --protocol tcp --destination-port 5432 \
  --query NetworkInsightsPath.NetworkInsightsPathId --output text)
NIA=$(aws ec2 start-network-insights-analysis --network-insights-path-id "$NIP" \
  --query NetworkInsightsAnalysis.NetworkInsightsAnalysisId --output text)
aws ec2 describe-network-insights-analyses --network-insights-analysis-ids "$NIA" \
  --query 'NetworkInsightsAnalyses[0].[Status,NetworkPathFound,Explanations[].ExplanationCode]'
```

`$API_ID` is one API instance's ID. Repeat the last command until the status is `succeeded`. The
answer is `NetworkPathFound: false` with the code **`ENI_SG_RULES_MISMATCH`**: the security group
on the database's network interface doesn't allow this traffic. A network ACL would show
`SUBNET_ACL_RESTRICTION` instead.

**Step 2. Fix the rule.** Remove the address range and allow the API's security group:

```bash
aws ec2 revoke-security-group-ingress --group-id "$DB_SG" \
  --protocol tcp --port 5432 --cidr 10.0.1.0/24
aws ec2 authorize-security-group-ingress --group-id "$DB_SG" \
  --protocol tcp --port 5432 --source-group "$API_SG"
aws ec2 start-network-insights-analysis --network-insights-path-id "$NIP"
```

The new analysis finds the path, and the `timeout` test prints `open`.

**Step 3. See the evidence with VPC Flow Logs.** A **flow log** records the traffic through a
network interface, subnet or VPC. It writes to CloudWatch Logs (lesson 17.2) through a role that
the flow logs service may assume; AWS's docs give this trust policy and permissions:

```json
// flow-logs-trust.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "Service": "vpc-flow-logs.amazonaws.com" },
      "Action": "sts:AssumeRole"
    }
  ]
}
```

```json
// flow-logs-policy.json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup", "logs:CreateLogStream", "logs:PutLogEvents",
        "logs:DescribeLogGroups", "logs:DescribeLogStreams"
      ],
      "Resource": "*"
    }
  ]
}
```

AWS's docs also recommend adding `aws:SourceAccount` and `aws:SourceArn` conditions to the trust
policy, so only your own flow logs can use the role; lesson 12.1 explains conditions. Create the
role, then a flow log for rejected traffic on the database's network interface:

```bash
ROLE_ARN=$(aws iam create-role --role-name cafe-flow-logs-role \
  --assume-role-policy-document file://flow-logs-trust.json --query Role.Arn --output text)
aws iam put-role-policy --role-name cafe-flow-logs-role \
  --policy-name write-flow-logs --policy-document file://flow-logs-policy.json
aws ec2 create-flow-logs --resource-type NetworkInterface --resource-ids "$DB_ENI" \
  --traffic-type REJECT --log-group-name /cafe/flow-logs \
  --deliver-logs-permission-arn "$ROLE_ARN" --max-aggregation-interval 60
```

Records arrive after a few minutes: AWS says flow logs typically reach CloudWatch Logs in about
five minutes. Search them for rejected traffic:

```bash
aws logs filter-log-events --log-group-name /cafe/flow-logs \
  --filter-pattern REJECT --query 'events[].message' --output text
```

A record in the default format reads like this:

```text
2 111122223333 eni-0a1b2c3d4e5f60718 10.0.11.25 10.0.12.40 49152 5432 6 3 180 1764750000 1764750060 REJECT OK
```

From left: version 2, the account, the network interface, the source (an API instance) and
destination (the database) addresses, source port, destination port 5432, protocol 6 (TCP),
packets, bytes, start and end times, the action **REJECT**, and the log status. Before the fix you
see these records; after it, none. Delete the flow log and the log group when you're done; stored
logs are charged.

## Recap

- A timeout usually means a security group or network ACL dropped the packets; "connection
  refused" means they arrived and nothing listened.
- A packet must pass the route, the network ACLs on both subnets and the destination's security
  group.
- Reachability Analyzer checks the configuration, names the blocking component and sends no
  packets; each analysis is charged.
- VPC Flow Logs record accepted and rejected traffic; `REJECT` records confirm a block.
- Use a security group, not an address range, as the source for tier-to-tier rules.

**You now know how to find out why traffic doesn't arrive.** Next, lesson 11.5 connects the café's
VPC to S3 and to other networks without opening it to the internet.
