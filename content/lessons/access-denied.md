---
slug: access-denied
title: "Access denied"
topic: access-for-applications
kind: troubleshoot
summary: "AccessDenied and UnauthorizedOperation: read which policy type refused, check who's asking, decode EC2's message, and fix the usual causes."
goal: "Read an access-denied message, find the identity with get-caller-identity, decode an EC2 authorization message, and fix missing allows and explicit denies."
requires: [least-privilege, roles-for-ec2]
api: ["aws sts get-caller-identity", "aws sts decode-authorization-message"]
aliases: []
tags: [iam, troubleshooting, access-denied, policies, sts]
related: [least-privilege, roles-for-ec2, iam-policies, s3-access]
---
## What you see

> **Key idea:** the request reached AWS and was **authenticated**, but **authorization** said no.

Three things go wrong in the café's first week with tighter policies.

**The API can't show a photo.** The route that lesson 12.2 tested now fails, and the API's log shows
an error from S3:

```text
AccessDenied: User: arn:aws:sts::111122223333:assumed-role/cafe-api-role/i-0abc…
is not authorized to perform: s3:GetObject on resource:
"arn:aws:s3:::cafe-photos-7f3a/photos/latte.jpg"
because no identity-based policy allows the s3:GetObject action
```

**A photo that "should be there" gives 403, not 404.** Asking for `menu/flat-white.jpg` fails with
`AccessDenied`, although the role may read everything under `menu/`.

**A developer can't stop an instance.** With the `cafe-developers` policy from lesson 12.1:

```text
An error occurred (UnauthorizedOperation) when calling the StopInstances
operation: You are not authorized to perform this operation. … Encoded
authorization failure message: 3mJXo1qyT…
```

## Why it happens

> **Key idea:** most messages say **who** asked, **what** for, and **which policy type** refused.

Many services, S3 included, now write access-denied messages in one form: *User* (the principal's
ARN) *is not authorized to perform* (the action) *on resource* (the ARN) and then a reason:

| The message ends with | Meaning |
|---|---|
| `because no identity-based policy allows …` | Implicit deny: nothing in the user's or role's policies allows it |
| `because no resource-based policy allows …` | A resource policy applied and didn't allow it |
| `with an explicit deny in a … policy` | A `Deny` matched; no `Allow` can override it |
| `because no permissions boundary allows …` | The boundary (lesson 12.1) cuts it |

If several policy types refuse, the message names only one, so fix it and try again. S3 gives this
detail only for requests from the same account or organization; others see a plain
`Access Denied`.

The three cases:

- **The photo route** asks for `photos/latte.jpg`, but the role allows `menu/*`. The message says
  it: no identity-based policy allows that resource.
- **The missing photo.** For a key that doesn't exist, S3 answers 404 only if you may list the
  bucket (`s3:ListBucket`). Without it, S3 says 403, so that nobody can probe which names exist.
  The photo isn't there; the 403 hides that.
- **EC2 encodes** the details, because they can contain information the caller shouldn't see. An
  administrator decodes it.

## How to fix it

> **Key idea:** check **who** is asking, read **which** policy refused, fix that policy, then **retry**.

**Step 1. Who is asking?** Many "denied" problems are the wrong identity: an old profile, an access
key in an environment variable, a different role. Run this where the failing code runs:

```bash
aws sts get-caller-identity --query Arn --output text
```

It needs no permissions. On the API's instance it prints `assumed-role/cafe-api-role/…`; on your
computer, your own user. If it's not who you expected, fix the credentials first (lesson 12.2: the
SDK's chain checks environment variables before the role).

**Step 2. Read the reason.** For the photo route, the fix is in the code (the key should start with
`menu/`), not in the policy. Widening the policy to `*` would hide the bug and grant far more.

**Step 3. Find what's really in the bucket.** As an administrator, list the prefix:

```bash
aws s3 ls "s3://cafe-photos-7f3a/menu/"
```

No `flat-white.jpg`: upload it, and the 403 becomes a 200. If the API should tell missing from
forbidden, give the role `s3:ListBucket` on the bucket with an `s3:prefix` condition, as in
lesson 4.3; then S3 returns 404 for missing photos.

**Step 4. Decode EC2's message.** Copy the encoded part into a variable and decode it as an
administrator (it needs `sts:DecodeAuthorizationMessage`):

```bash
MSG='3mJXo1qyT…'
aws sts decode-authorization-message \
  --encoded-message "$MSG" \
  --query DecodedMessage --output text
```

The JSON shows whether there was an explicit deny, the principal, the action, the resource and the
values of the request's condition keys. Here the instance's tags have no `Project`: someone launched
it untagged, so the tag condition doesn't match. Tag it, and the developer can stop it:

```bash
aws ec2 create-tags --resources i-0abc123def4567890 \
  --tags Key=Project,Value=cafe
```

**Step 5. Explicit denies.** If the message says `with an explicit deny`, adding an `Allow` changes
nothing. Find the `Deny` it names (a bucket policy, an SCP, a boundary or an identity policy) and
decide whether it's right. Lesson 4.3's `Deny` on `s3:DeleteObject` is doing its job.

**Step 6. Retry after a change.** IAM changes take effect within seconds rather than instantly
everywhere; if a fix seems not to work, wait a moment before changing more.

> **You might think:** "Access denied, so I'll attach `AdministratorAccess` and see if it works."
>
> **Actually:** that hides the cause and leaves the access behind. The message already names the
> action and the policy type. Grant that one action on that one resource.

## Recap

- An access-denied error means the request was authenticated but not authorized.
- The message names the principal, the action, the resource and the policy type that refused.
- `aws sts get-caller-identity` shows who is really asking; check it first.
- S3 returns 403 instead of 404 for a missing key unless the caller may list the bucket.
- EC2's encoded messages decode with `aws sts decode-authorization-message`; explicit denies need
  the `Deny` changed, not another `Allow`.

**You now know how to read and fix Access Denied.** Next, chapter 13 moves the database password out
of the code: lesson 13.1 covers Secrets Manager and Parameter Store.
