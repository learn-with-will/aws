---
slug: amazon-route-53
title: "Amazon Route 53"
topic: dns-and-content-delivery
kind: task
summary: "The café's own domain name: DNS in plain words, hosted zones and records, alias records to the load balancer, routing policies and health checks."
goal: "Explain how DNS finds the café, create a hosted zone and records, point the zone apex at an ALB with an alias record, and choose a routing policy."
requires: [application-load-balancers, edge-locations]
api: ["aws route53 create-hosted-zone", "aws route53 change-resource-record-sets", "aws route53 test-dns-answer"]
aliases: [route-53-hosted-zones-and-records, route-53-routing-policies]
tags: [route-53, dns, hosted-zones, alias-records, routing-policies]
related: [amazon-cloudfront, application-load-balancers, edge-locations, high-availability]
---
## Why you need it

> **Key idea:** customers should type **`cornercafe.example`**, not a load balancer's generated name.

The café's API answers at an address like `cafe-alb-1234567890.eu-west-1.elb.amazonaws.com`. Nobody
will remember that, it can't go on a menu card, and it changes if the load balancer is ever
replaced. The café needs its own **domain name**, and a service that turns that name into the right
AWS resource. That's **DNS**, and on AWS it's **Amazon Route 53**.

## DNS in plain words

> **Key idea:** DNS turns a **name** into an **address**, by asking the domain's **name servers**.

The **Domain Name System (DNS)** is the internet's directory. When a phone opens
`www.cornercafe.example`, a **DNS resolver**, usually run by the phone's network provider, finds the
**name servers** responsible for `cornercafe.example` and asks them for the address. The answer
comes from a **record**:

| Type | Answers with |
|---|---|
| `A` | An IPv4 address |
| `AAAA` | An IPv6 address |
| `CNAME` | Another name to look up instead |
| `MX` | The mail servers for the domain |
| `TXT` | Text, for example to prove you own the domain |
| `NS` | The domain's name servers |

Every record has a **TTL** (time to live): how many seconds resolvers may keep the answer before
asking again. A long TTL means fewer queries; a short one means changes reach customers sooner.

Route 53 does three jobs, in any combination: it **registers** domain names, it **answers DNS
queries** for them, and it **checks the health** of resources so it can route around failures.

## Hosted zones

> **Key idea:** a **hosted zone** holds a domain's records; the domain's **registrar** must point to its **name servers**.

A **hosted zone** is the container for one domain's records. A **public hosted zone** answers on the
internet; a **private hosted zone** answers only inside the VPCs you associate with it, which suits
internal names such as `db.cafe.internal`.

When you create a public hosted zone, Route 53 adds two records itself: an `NS` record listing the
**four name servers** assigned to the zone, and an `SOA` record with details about the zone. The
zone does nothing on the internet yet. The **registrar**, the company where the domain is
registered, must list those four name servers for the domain; that step is called **delegation**.

You can register the domain with Route 53 itself, which creates the hosted zone for you. A domain
costs a yearly fee that depends on its ending (`.com`, `.ie` and so on), and the Route 53 docs note
that **AWS credits can't pay for registering a new domain**. A hosted zone has a monthly charge, and
queries are charged too.

## Alias records

> **Key idea:** an **alias record** points a name straight at an **AWS resource**, even at the **zone apex**.

The café wants `cornercafe.example` itself, the **zone apex**, to reach the load balancer. A `CNAME`
can't do that: DNS doesn't allow a `CNAME` at the apex. Route 53 adds its own kind of record, the
**alias record**, which points an `A` or `AAAA` record at an AWS resource such as a load balancer,
a CloudFront distribution or an S3 website endpoint. Route 53 looks up the resource's current
addresses itself.

Two more reasons to prefer aliases: Route 53 **doesn't charge** for alias queries to AWS resources,
and an alias follows the resource when its addresses change. The record names the load balancer by
its DNS name and its **canonical hosted zone ID**, both shown by `aws elbv2 describe-load-balancers`:

```json
// apex-alias.json
{
  "Changes": [
    { "Action": "UPSERT",
      "ResourceRecordSet": { "Name": "cornercafe.example", "Type": "A",
        "AliasTarget": {
          "HostedZoneId": "Z32O12XQLNTSW2",
          "DNSName": "cafe-alb-1234567890.eu-west-1.elb.amazonaws.com",
          "EvaluateTargetHealth": true } } }
  ]
}
```

With `EvaluateTargetHealth`, Route 53 treats the load balancer as unhealthy when a target group
has no healthy targets, which matters once a record has somewhere else to send traffic.

## Routing policies

> **Key idea:** a **routing policy** decides **which** record answers when several share a name.

Each record has a **routing policy**. **Simple** routing returns the one record there is. The others
choose between several records with the same name:

- **Weighted**: in proportions you set, for example 90 % to the current version and 10 % to a new
  one. A weight of 0 stops traffic to a record.
- **Failover**: to a primary while its **health check** passes, otherwise to a secondary.
- **Latency**: to the Region with the lowest latency for the user.
- **Geolocation** and **geoproximity**: by where the user is, or how close they are to your
  resources.
- **IP-based**: by the address range the query comes from.
- **Multivalue answer**: up to eight healthy records at random.
- **AZ-affinity**: to resources in the same Availability Zone, or Region, as the query, falling back
  to a wider area.

A **Route 53 health check** sends automated requests over the internet to an endpoint and
marks it unhealthy when they fail. For a load balancer, use `EvaluateTargetHealth` instead: AWS
advises against Route 53 health checks for the instances behind a load balancer, which has its own.

> **You might think:** "Weighted or latency routing balances load like an ALB."
>
> **Actually:** DNS only chooses which address a resolver gets, and resolvers keep it for the TTL.
> Routing policies steer customers between whole sites or Regions; the load balancer spreads
> requests inside one.

## Try it

You need a domain you own: an unused one, or a test subdomain such as `test.yourdomain.com`.
Creating a hosted zone changes nothing on the internet until the registrar points to it, so this is
safe. If you don't own a domain, read along. **Cost:** a hosted zone deleted within 12 hours isn't
charged; DNS queries are charged per million, so a few tests cost almost nothing.

**Step 1. The hosted zone.**

```bash
export AWS_REGION=eu-west-1
DOMAIN=cornercafe.example
ZONE=$(aws route53 create-hosted-zone --name "$DOMAIN" \
  --caller-reference "cafe-$(date +%s)" \
  --query HostedZone.Id --output text)
ZONE=${ZONE##*/}
aws route53 get-hosted-zone --id "$ZONE" \
  --query DelegationSet.NameServers --output text
```

Replace `cornercafe.example` with your domain. The output lists the zone's four name servers. The
`--caller-reference` is any unique string; it stops a retried command from creating a second zone.

**Step 2. Two weighted records for `www`.** They point at documentation addresses from the range
`192.0.2.0/24`, reserved for examples, so nothing real is affected:

```json
// www-weighted.json
{
  "Comment": "Two weighted test records for www",
  "Changes": [
    { "Action": "CREATE",
      "ResourceRecordSet": { "Name": "www.cornercafe.example", "Type": "A",
        "SetIdentifier": "current", "Weight": 90, "TTL": 60,
        "ResourceRecords": [{ "Value": "192.0.2.10" }] } },
    { "Action": "CREATE",
      "ResourceRecordSet": { "Name": "www.cornercafe.example", "Type": "A",
        "SetIdentifier": "new", "Weight": 10, "TTL": 60,
        "ResourceRecords": [{ "Value": "192.0.2.20" }] } }
  ]
}
```

```bash
sed -i "s/cornercafe\.example/$DOMAIN/" www-weighted.json
CHANGE=$(aws route53 change-resource-record-sets --hosted-zone-id "$ZONE" \
  --change-batch file://www-weighted.json --query ChangeInfo.Id --output text)
aws route53 wait resource-record-sets-changed --id "$CHANGE"
```

The waiter returns when the change has reached all of Route 53's name servers (status `INSYNC`).

**Step 3. Ask Route 53.** `test-dns-answer` shows what Route 53's name servers answer, without
waiting for delegation:

```bash
for i in 1 2 3 4 5 6 7 8; do
  aws route53 test-dns-answer --hosted-zone-id "$ZONE" \
    --record-name "www.$DOMAIN" --record-type A \
    --query RecordData --output text
done
```

Most answers are `192.0.2.10` and an occasional one `192.0.2.20`: about nine to one over many
queries.

**Step 4. Clean up.** A zone can only be deleted when just its `NS` and `SOA` records are left:

```bash
sed 's/"CREATE"/"DELETE"/' www-weighted.json > www-delete.json
CHANGE=$(aws route53 change-resource-record-sets --hosted-zone-id "$ZONE" \
  --change-batch file://www-delete.json --query ChangeInfo.Id --output text)
aws route53 wait resource-record-sets-changed --id "$CHANGE"
aws route53 delete-hosted-zone --id "$ZONE"
```

With a real domain, the next steps would be to copy the four name servers to the registrar and
create `apex-alias.json`'s record for the café's load balancer.

## Common mistakes

- **Creating a zone and forgetting delegation.** The registrar must list the zone's name servers.
- **A `CNAME` at the zone apex.** DNS doesn't allow it; use an alias record.
- **A long TTL right before a change.** Lower it a day ahead, so the change reaches customers fast.
- **Expecting DNS to balance load per request.** Resolvers cache answers for the TTL.
- **Paying for a domain with credits.** Domain registration isn't covered by AWS credits.

## Recap

- DNS turns names into addresses; records such as `A`, `CNAME` and `MX` hold the answers, each with
  a TTL.
- Route 53 registers domains, answers DNS queries from hosted zones, and checks health.
- A public hosted zone works once the registrar delegates the domain to its four name servers.
- Alias records point names, even the zone apex, at AWS resources, and their queries are free.
- Routing policies choose between records: weighted, failover, latency, geolocation, geoproximity,
  IP-based, multivalue answer and AZ-affinity.

**You now know how a name like `cornercafe.example` reaches the café's load balancer.** Next,
lesson 20.2 puts Amazon CloudFront in front, so photos load fast everywhere and only over HTTPS.
