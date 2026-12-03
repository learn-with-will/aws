---
slug: loose-coupling
title: "Loose coupling"
topic: messaging-and-events
kind: concept
summary: "Why the order form shouldn't wait for the kitchen printer: queues, topics and event buses, what each one is for, and the café's order flow built from them."
goal: "Explain tight and loose coupling, tell queues, topics and event buses apart, describe at-least-once delivery and idempotent consumers, and pick one for a job."
requires: [lambda-triggers, elastic-load-balancing]
aliases: [loosely-coupled-architectures]
tags: [messaging, decoupling, sqs, sns, eventbridge]
related: [amazon-sqs, amazon-sns, amazon-eventbridge, lambda-triggers]
---
## Why you need it

> **Key idea:** when one part **waits** for another, the slowest part decides how the whole app behaves.

When a customer orders online, the café's API saves the order and then sends it to the kitchen
printer. One lunchtime the printer jams. Every order request now hangs until it times out, and
customers see an error, even though their order could have been saved and printed a minute later.

The API and the printer are **tightly coupled**: one can't work unless the other works at the same
moment. **Loose coupling** puts something in between that holds the work, so each part can be slow,
busy or briefly down without breaking the other. AWS offers three such in-betweens: **queues**,
**topics** and **event buses**.

## Queues

> **Key idea:** a **queue** holds messages until **one** consumer takes and finishes each of them.

A **queue** is a waiting line for work. A **producer** sends a **message**; it waits in the queue
until a **consumer** receives it, does the work and deletes it. If the consumer is down, messages
simply wait; if lunch brings a burst, the queue absorbs it and the consumer works through at its own
pace.

```sequence
@steps
actor api: Order API | saves the order @primary
actor q: SQS queue | cafe-orders @amber
actor k: Kitchen | prints tickets @blue
api -> q: send order 1042
q -> api: stored
note api: answers the customer at once
note k: printer jammed, nothing happens
k -> q: receive (printer fixed)
q -> k: order 1042
k -> q: delete 1042 (printed)
```

The customer gets an answer as soon as the order is in the queue. **Amazon SQS** (Simple Queue
Service) is AWS's queue; lesson 16.2 builds `cafe-orders`.

## Topics

> **Key idea:** a **topic** pushes a **copy** of every message to **each** subscriber.

Sometimes several parts care about the same thing. When an order is placed, the kitchen must print
it, and the owner wants an e-mail about large orders. With a queue, only one consumer gets each
message. A **topic** works the other way: **publishers** send a message once, and the topic pushes
a copy to every **subscriber**: queues, functions, e-mail addresses, HTTPS endpoints. This is
**publish/subscribe**, and sending one message to many is called **fan-out**.

**Amazon SNS** (Simple Notification Service) provides topics. A topic doesn't store messages for
later reading: SNS retries delivery to a subscriber that's down, and once its retries run out it
discards the copy, unless that subscription has a dead-letter queue. That's why queues often
subscribe to topics: the queue keeps the message until its consumer is ready.
Lesson 16.3 sends `cafe-order-placed` to the kitchen's queue and the owner's inbox.

## Event buses

> **Key idea:** an **event bus** routes each **event** to targets by **rules** that match its **content**.

An **event** is a record that something happened: "order 1042 was placed", "an instance stopped".
An **event bus** receives events from many sources and uses **rules** to decide where each goes,
based on what's inside it: its source, its type, any field of its details.

**Amazon EventBridge** provides event buses. Every account has a **default event bus** that receives
events from AWS services, such as EC2 reporting that an instance changed state, and you can create
your own, such as `cafe-events`, for the café's events. Lesson 16.4 routes them.

## Which one

> **Key idea:** **work** for one worker: a **queue**; **news** for many: a **topic**; **events** routed by content: an **event bus**.

| Need | Use |
|---|---|
| Work done once, at the worker's pace | SQS queue |
| One message to many subscribers | SNS topic |
| Route events by their content | EventBridge bus |

They combine: the café publishes to a topic, and a queue subscribed to it buffers the kitchen's work.

## Delivered at least once

> **Key idea:** messages can arrive **twice**, so consumers must be **idempotent**.

These services are built to avoid losing messages, and the price is occasional duplicates. SQS
standard queues promise **at-least-once delivery**: every message arrives, and occasionally one
arrives more than once. Lambda's asynchronous retries (lesson 8.3) can repeat an event too.

So a consumer must be **idempotent**: handling the same message twice has the same effect as once.
The kitchen can remember order IDs it has printed; the loyalty table can store the order ID with each
stamp and refuse a second one with a condition (lesson 15.2).

> **You might think:** "Putting a queue in the middle makes the app slower."
>
> **Actually:** the customer's request gets faster: the API answers once the message is stored,
> instead of waiting for the printer. The *work* may finish a little later, and for a kitchen ticket
> that's fine. Keep synchronous calls for answers the customer must see now, such as the menu.

## Common mistakes

- **Coupling everything.** Calls that must answer now (prices, stock) stay synchronous.
- **A queue where many need the message.** Only one consumer gets each one; use a topic.
- **Assuming exactly once.** Design every consumer to cope with duplicates.
- **No place for failures.** Messages that keep failing need a dead-letter queue (lesson 16.2).

## Recap

- Tight coupling makes one part's failure everyone's failure; loose coupling puts work in between.
- Queues (SQS) hold work for one consumer; topics (SNS) push copies to every subscriber.
- Event buses (EventBridge) route events by their content; AWS services send theirs to the default
  bus.
- Delivery is at least once, so consumers must be idempotent.

**You now know why the café's parts shouldn't wait for each other.** Next, lesson 16.2 builds the
kitchen's queue with Amazon SQS.
