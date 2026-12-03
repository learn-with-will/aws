---
slug: aws-management-console
title: "The AWS Management Console and CloudShell"
topic: aws
kind: task
summary: "Find your way around the console: the Region selector, search, Unified Settings and favorites, then AWS CloudShell, a browser terminal that's already signed in."
goal: "Navigate the console, set a default Region, explain why resources can seem to vanish, and run AWS CLI commands in CloudShell without installing anything."
requires: [administrative-user]
aliases: [aws-management-console-and-cloudshell]
tags: [console, cloudshell, regions, navigation, browser-terminal]
related: [aws-cli, regions, administrative-user, budgets-and-billing-alerts]
---
## Why you need it

> **Key idea:** the **console** is AWS's website; **CloudShell** is a terminal inside it.

You're signed in as `cafe-admin` from lesson 2.3. The page in front of you is the **AWS Management
Console**, the website for using AWS by clicking. It's where you'll look at what you've built, read
graphs and check the bill.

The console has a few habits that confuse every beginner, the Region selector above all. This
lesson tours the parts you'll use, sets the course's Region as your default, and opens **AWS
CloudShell**, where you can run commands without installing anything.

## The navigation bar

> **Key idea:** the top bar holds **search**, the **Region**, **settings** and your **account** menu.

Everything starts from the bar at the top of every console page:

- **Search** finds services by name, so you rarely need a menu. Type `S3` or `IAM` and choose the
  service.
- **Favorites** are services you pin to the bar for quick access. Pin the few the café uses.
- The **Region** selector shows the name of the current Region, such as **Europe (Ireland)**.
  Choose it to switch.
- The **gear icon** (⚙) opens settings; **See all user settings** leads to **Unified Settings**.
- Your **account name** opens a menu with **Account**, **Security credentials** and sign out.

Each service has its own console page, with a navigation pane on the left. They look alike, but each
service shows only its own resources.

## The Region selector

> **Key idea:** most consoles show resources from **one Region** at a time.

For many services you choose the Region where your resources live. A few, such as IAM, don't need a
Region at all. AWS's console guide adds a warning worth remembering: if you created something and
can't see it, the console may be showing a **different Region**, because resources such as EC2
instances belong to the Region where they were created.

This course works in **Europe (Ireland)**, code `eu-west-1`. Lesson 3.1 explains how to choose a
Region; for now, make it your default so the console always opens there. Without a default, the
console uses the last Region you visited.

> **You might think:** "My server disappeared."
>
> **Actually:** it's usually still running, in another Region. Check the Region selector before
> anything else. A forgotten server in another Region keeps costing money, which is one more reason
> for the budget in lesson 5.2.

## AWS CloudShell

> **Key idea:** **CloudShell** is a terminal in your browser, **already signed in** as you, with the AWS CLI installed.

AWS CloudShell is a browser-based shell you open from the console. Its docs list what you get:

- **Already signed in.** The credentials you used to sign in to the console are available in the
  shell, so the AWS CLI works without any setup.
- **Tools installed.** It runs on Amazon Linux 2023 with AWS CLI version 2 and other development
  tools; you can use Bash, PowerShell or Z shell.
- **A home directory that persists.** Each Region gives you 1 GB of storage in `$HOME` that survives
  between sessions. If you stop using CloudShell in a Region, that data is deleted after 120 days.
  Everything outside `$HOME` is recycled when the session ends.
- **No extra charge.** CloudShell itself is free; you pay for whatever you create with it.

Two limits to know: a session ends after 20–30 minutes without keyboard or mouse input, and your
files live in the Region you opened CloudShell in. Open it in `eu-west-1`, and your files will be
there next time.

## Clicking or scripting

> **Key idea:** click to **look and learn**; use commands for anything you'll **repeat**.

The console is best for exploring, reading dashboards and one-off checks. Commands are better for
anything you'll do again: they can be copied, reviewed and run the same way twice. Both call the
same APIs (lesson 2.1). This course shows commands for building things, and the console where AWS
expects it or where it's clearer.

AWS also has a **mobile app** for checking on resources from a phone. It's handy for a glance at an
alarm, not for building.

## Try it

Signed in as `cafe-admin`. Everything here is free.

**Step 1. Set your default Region.** Choose the gear icon (⚙), then **See all user settings**. Next
to **Localization and default Region**, choose **Edit**, set **Default Region** to **Europe
(Ireland)**, and choose **Save settings**.

**Step 2. Pin favorites.** Search for **IAM**, **S3**, **EC2** and **Billing and Cost Management**,
and add each to your favorites.

**Step 3. Open CloudShell.** Make sure the Region selector shows **Europe (Ireland)**, then choose
the **CloudShell** icon in the navigation bar (or type `CloudShell` in the search box).

**Step 4. Ask AWS who you are.** In CloudShell:

```bash
aws --version
aws sts get-caller-identity
```

The second command returns something like this, with your own account ID:

```text
{
    "UserId": "AIDASAMPLEUSERID",
    "Account": "123456789012",
    "Arn": "arn:aws:iam::123456789012:user/cafe-admin"
}
```

That's the proof that CloudShell signed you in as `cafe-admin`, not as root.

**Step 5. Keep a file.** Create a notes file in your home directory, close the tab, and reopen
CloudShell in the same Region; the file is still there:

```bash
echo "cafe: eu-west-1" > ~/notes.txt
cat ~/notes.txt
```

## Common mistakes

- **Working in the wrong Region.** Check the selector before creating anything and when something
  "disappears".
- **Signing in as root to explore.** Use `cafe-admin`; CloudShell runs as whoever is signed in.
- **Keeping important files only in CloudShell.** They're tied to one Region and deleted after 120
  days without use.
- **Leaving long tasks in CloudShell.** Sessions end after 20–30 minutes of inactivity.

## Recap

- The navigation bar has search, favorites, the Region selector, settings and your account menu.
- Most consoles show one Region at a time; missing resources are usually in another Region.
- Set a default Region in Unified Settings; this course uses Europe (Ireland), `eu-west-1`.
- CloudShell is a free, already signed-in terminal with the AWS CLI and 1 GB of persistent `$HOME`
  per Region.
- Click to explore; script what you'll repeat.

**You now know how to find your way around the console and use CloudShell.** Next, lesson 2.5 sets up
the AWS CLI on your own computer, still without any access keys.
