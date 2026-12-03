---
slug: aws-cli
title: "The AWS CLI"
topic: aws
kind: task
summary: "Install AWS CLI v2, sign it in with aws login and no access keys, set the course Region, and read any command: service, operation, options, output and help."
goal: "Install the AWS CLI, sign in with aws login, set the Region, shape output with --output and --query, find help, and break long commands in Bash and PowerShell."
requires: [administrative-user, aws-management-console]
api: ["aws login", "aws sts get-caller-identity", "aws ec2 describe-regions"]
aliases: [aws-cli-fundamentals]
tags: [aws-cli, aws-login, profiles, query, output, command-line]
related: [aws-management-console, administrative-user, iam-roles, a-leaked-access-key]
---
## Why you need it

> **Key idea:** the **AWS CLI** runs AWS from your own terminal, and `aws login` signs it in with **no access keys**.

CloudShell (lesson 2.4) is handy, but the café's work happens on your own computer: the API's code,
its files and scripts live there. The **AWS Command Line Interface (AWS CLI)** is AWS's open-source
tool for running AWS commands from your own terminal.

For years, the CLI was set up with **access keys**: a long-term key ID and secret, saved in a file.
Those keys leak: into a Git repository, a shared laptop, a screenshot (lesson 13.2 is about exactly
that). Since AWS CLI 2.32.0, `aws login` signs the CLI in with your console sign-in instead, and this
course uses it everywhere.

## Installing AWS CLI version 2

> **Key idea:** install **version 2**, and check that it's **2.32.0 or later** for `aws login`.

AWS's install guide has an installer for each system:

- **Windows:** the install script (recommended), which installs for the current user without admin
  rights; the command is below. An MSI installer is also available.
- **macOS:** the `AWSCLIV2.pkg` installer.
- **Linux:** the `awscli-exe-linux-x86_64.zip` (or `aarch64`) bundle and its `install` script.

On Windows, run the install script from a PowerShell prompt:

```powershell
irm https://awscli.amazonaws.com/v2/install.ps1 | iex
```

Then check the version:

```bash
aws --version
```

It prints something like this:

```text
aws-cli/2.43.2 Python/3.14.10 Windows/11 exe/AMD64
```

`aws login` needs
**2.32.0 or later**. If you don't want to install anything, CloudShell already has the CLI and is
already signed in.

## Signing in with aws login

> **Key idea:** `aws login` opens your **browser**, you sign in as usual, and the CLI gets **temporary** credentials.

Run it in your terminal:

```bash
aws login
```

The first time, it asks for a Region, because no profile is set up yet; enter `eu-west-1`. Then it
opens your browser, where you sign in as `cafe-admin` (or pick a console session you already have),
and you return to the terminal. If the computer has no browser, `aws login --remote` prints a URL
to open on another device and asks for the code it shows.

Behind the scenes, the CLI stores **temporary credentials** and refreshes them automatically for up
to 12 hours, after which you run `aws login` again. It writes a **profile** named `default` to the
CLI's config file (`~/.aws/config`):

```ini
# ~/.aws/config
[default]
login_session = arn:aws:iam::123456789012:user/cafe-admin
region = eu-west-1
```

There's no key and no secret in it. IAM users need permission to use `aws login`, through the AWS
managed policy **SignInLocalDevelopmentAccess**; `cafe-admin`'s **AdministratorAccess** allows every
action, so it's already covered. When you're done, `aws logout` deletes the cached credentials.

> **You might think:** "Everybody runs `aws configure` and pastes in an access key."
>
> **Actually:** that's the older way, and AWS now recommends `aws login` for local development, even
> instead of creating root access keys. Long-term keys are for the rare program that can't use
> anything else; lesson 4.4 shows what programs use instead.

## Profiles and the Region

> **Key idea:** a **profile** is a named set of settings; `AWS_REGION` overrides the Region for one terminal.

A **profile** groups settings such as the sign-in session and the Region. `default` is used unless
you name another with `--profile`, for example `aws login --profile cafe-prod` for a second account
later.

This course keeps the Region in an environment variable, so every command shows which Region it
uses and you can pick your own:

```bash
export AWS_REGION=eu-west-1
```

The CLI's docs give the order: `--region` on a command beats `AWS_REGION`, which beats the
profile's `region` setting. In PowerShell, set it with `$env:AWS_REGION = "eu-west-1"`.

## The shape of a command

> **Key idea:** `aws` + **service** + **operation** + **options**, in that order.

```bash
aws ec2 describe-regions --output table
```

- `ec2` is the **command**: usually one AWS service.
- `describe-regions` is the **subcommand**: the operation to perform.
- `--output table` is an **option**. Options can come in any order after the operation.

Four global options work with almost every command:

| Option | What it does |
|---|---|
| `--region` | The Region for this command only |
| `--output` | `json` (default), `yaml`, `text` or `table` |
| `--query` | Picks part of the result |
| `--profile` | Uses another profile |

`--query` uses **JMESPath**, a query language for JSON. This prints only the Region names, as text:

```bash
aws ec2 describe-regions \
  --query "Regions[].RegionName" \
  --output text
```

The output is something like this, all on one line with tabs between names:

```text
eu-north-1  ap-south-1  eu-west-3  eu-west-2  eu-west-1  ...
```

To find anything else, add `help` at any level: `aws help`, `aws ec2 help`, or
`aws ec2 describe-regions help`, which lists every option and ends with examples.

## Line breaks in Bash and PowerShell

> **Key idea:** a long command continues with `\` in **Bash** and a **backtick** in PowerShell.

This course writes long commands with one option per line, in Bash. Bash continues a line with a
backslash (`\`) at its end. PowerShell uses a backtick (`` ` ``) instead, and Windows Command
Prompt a caret (`^`). The same command in PowerShell:

```powershell
aws ec2 describe-regions `
  --query "Regions[].RegionName" `
  --output text
```

Quotes differ too: the CLI's docs suggest single quotes around JSON in Bash. When a copied command
fails at the end of its first line, the line break is the first thing to check.

## Try it

You need `cafe-admin` from lesson 2.3. Everything here is free.

**Step 1. Install and check.** Install the CLI as above and run `aws --version`.

**Step 2. Sign in.** Run `aws login`, enter `eu-west-1` when asked, and sign in in the browser.

**Step 3. Check who you are.**

```bash
aws sts get-caller-identity
```

The `Arn` must end in `user/cafe-admin`. If it says `root`, run `aws logout` and sign in again as
`cafe-admin`.

**Step 4. Shape some output.** Run the `describe-regions` command above with `--output table`, then
with the `--query` version. Then run `aws ec2 describe-regions help` and find the `--all-regions`
option.

**Step 5. Sign out.** `aws logout` when you're done for the day.

## Common mistakes

- **Using AWS CLI version 1 or an old version 2.** `aws login` needs 2.32.0 or later.
- **Creating access keys to make the CLI work.** `aws login` needs none.
- **Forgetting the Region.** Without one, commands go to the wrong place or fail; set `AWS_REGION`.
- **Pasting Bash line breaks into PowerShell.** Change `\` to a backtick.
- **Signing the CLI in as root.** Check with `aws sts get-caller-identity`.

## Recap

- Install AWS CLI version 2, at least 2.32.0, or use CloudShell.
- `aws login` signs the CLI in through your browser with temporary credentials, refreshed for up to
  12 hours; `aws logout` ends it. No access keys.
- Profiles hold settings; `AWS_REGION` overrides the profile's Region, and `--region` overrides both.
- A command is `aws` + service + operation + options; `--output`, `--query` and `help` work
  everywhere.
- Bash continues lines with `\`, PowerShell with a backtick.

**You now know how to drive AWS from your own terminal without storing a single key.** Next,
chapter 3 explains the Regions and Availability Zones behind that `eu-west-1`.
