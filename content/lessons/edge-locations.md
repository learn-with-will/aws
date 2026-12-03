---
slug: edge-locations
title: "Edge locations"
topic: global-infrastructure
kind: concept
summary: "AWS beyond its Regions: edge locations for CloudFront and Route 53, and Local Zones, Wavelength Zones and Outposts that bring AWS closer to users."
goal: "Explain what an edge location does for CloudFront and Route 53, tell Local Zones, Wavelength Zones and Outposts apart, and pick what the café needs."
requires: [regions, availability-zones]
api: []
aliases: [edge-locations-and-points-of-presence]
tags: [edge-locations, cloudfront, route-53, local-zones, wavelength, outposts]
related: [regions, availability-zones, amazon-cloudfront, amazon-route-53]
---
## Why you need it

> **Key idea:** a Region is far from **some** users; AWS has smaller sites **closer** to them.

The café's app will run in `eu-west-1`, in Ireland. A customer in town opens the menu page on their
phone: the request travels to Ireland and the answer travels back. For the menu page, the photos
and the café's web address, that trip happens again and again, for every customer, for files that
hardly ever change.

AWS also runs much smaller sites, far more widely spread than its Regions, that can answer some
requests near the user. This lesson explains those **edge locations**, and three ways AWS brings
fuller services closer to users: Local Zones, Wavelength Zones and Outposts.

## Edge locations

> **Key idea:** an **edge location** (or **point of presence**) is a site near users where CloudFront keeps **copies** of your files.

**Amazon CloudFront** (lesson 20.2) is AWS's **content delivery network**: a service that delivers
web content through a worldwide network of data centers called **edge locations**. CloudFront's docs
also call them **points of presence (POPs)**. Here's how they serve the café's menu page:

1. A customer asks for the page. DNS (the internet's address book) sends the request to the edge
   location that can serve it best, typically the nearest in terms of latency.
2. If that edge location already has a copy of the page, it returns it at once.
3. If not, it fetches the page from the **origin**, the place where the real file lives (for the
   café, an S3 bucket in Ireland), returns it, and keeps a copy for the next customer.

By default a copy stays at an edge location for 24 hours before CloudFront fetches it again; lesson
20.2 changes that. Between the POPs and the origin, CloudFront also has **regional edge caches**:
larger caches that keep files that aren't popular enough to stay at a POP, such as older product
photos.

> **You might think:** "An edge location is a small Region. I can run my server there."
>
> **Actually:** an edge location doesn't host your EC2 instances or databases. It serves copies of
> content and runs the edge parts of a few services. Your app still runs in its Region.

## Services at the edge

> **Key idea:** **CloudFront** and **Route 53** answer users from the edge; their settings are **global**.

Two services from lesson 3.1's list of global services use these sites:

| Service | What the edge does |
|---|---|
| CloudFront | Serves cached copies of files |
| Route 53 | Answers DNS questions |

**Amazon Route 53** (lesson 20.1) is AWS's **DNS** service: it turns a name such as the café's web
address into the address of a server. AWS's fault isolation guide lists Route 53 and CloudFront as
services whose request-serving part runs in the global points-of-presence network, while they're
managed from `us-east-1`. AWS WAF, a web firewall for CloudFront (lesson 21.3), and AWS Global
Accelerator also work from the edge.

## Local Zones

> **Key idea:** a **Local Zone** is an **extension of a Region** placed near a large city, for apps that need very low latency.

A **Local Zone** puts compute, storage, databases and other selected services close to large
population and industry centers. It belongs to a parent Region, and its code says both:
`us-west-2-lax-1` is a Local Zone in Los Angeles, extending `us-west-2` (Oregon).

AWS names its uses: real-time gaming, live streaming, virtual workstations, moving applications
out of an office nearby, and data that must stay in a particular state or city. To use one, you
enable it, create a subnet in it, and launch resources into that subnet. Only some services are
offered there; AWS publishes the list.

## Wavelength Zones

> **Key idea:** a **Wavelength Zone** puts AWS compute **inside a mobile network**, for apps on phones.

**AWS Wavelength** deploys AWS compute and storage at the edge of telecommunication carriers' **5G**
networks. A **Wavelength Zone** is an isolated zone at the carrier's location, tied to a Region and
managed from it. A **carrier gateway** lets traffic in from the carrier's network and out to it and
the internet, so phones on that network reach your app close by. Like a Local Zone, it must be opted in to before you can create a subnet there.

## AWS Outposts

> **Key idea:** **Outposts** brings AWS hardware into **your own building**, managed by AWS.

**AWS Outposts** is AWS compute and storage capacity installed at a customer's site. AWS operates,
monitors and manages it as part of a Region. You create subnets on the Outpost and launch EC2
instances, EBS volumes, ECS clusters or RDS databases there with the same APIs and tools as in the
Region. It suits apps that need very low latency to equipment on site, or data that must be
processed locally.

> **You might think:** "With Outposts, the café keeps its own server room and gets AWS for free."
>
> **Actually:** an Outpost is AWS's capacity, operated and managed by AWS as part of a Region. It's
> for businesses that must keep work on site, not a way to turn the café's old server into AWS.

## What the café needs

> **Key idea:** the café needs **CloudFront and Route 53**, not Local Zones, Wavelength or Outposts.

| Option | For the café? |
|---|---|
| Edge locations (CloudFront, Route 53) | Yes, chapter 20 |
| Local Zones | No: Ireland is close enough |
| Wavelength Zones | No: a normal website |
| Outposts | No: no work must stay on site |

The menu page and photos change rarely and are read often, which is exactly what CloudFront's
copies are for. The orders themselves go to the API in `eu-west-1`.

## Common mistakes

- **Expecting edge locations to run your app.** They serve copies; the app runs in its Region.
- **Choosing a Local Zone for a normal website.** A nearby Region plus CloudFront is usually
  enough; Local Zones are for apps with very strict latency needs.
- **Forgetting that edge copies can be stale.** Changed files reach users after the copy expires,
  or after you clear it (lesson 20.2).
- **Treating Outposts as on-premises hardware you own.** AWS runs it as part of a Region.

## Recap

- Edge locations (points of presence) are sites near users where CloudFront keeps copies of files;
  regional edge caches sit between them and the origin.
- Route 53 answers DNS questions from the edge; CloudFront and Route 53 are global services.
- Local Zones extend a Region to a nearby city; Wavelength Zones sit inside 5G carrier networks;
  both must be enabled before use.
- Outposts installs AWS-managed capacity in your own building, as part of a Region.
- The café uses CloudFront and Route 53 in chapter 20, and none of the other three.

**You now know how AWS reaches beyond its Regions.** Next, chapter 4 starts with the question of
who looks after what: the shared responsibility model.
