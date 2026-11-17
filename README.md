# AWS Learn

Learn Amazon Web Services in five-minute bites: cloud fundamentals, IAM, EC2, S3, VPC networking, load balancing, databases, serverless, CloudWatch, and production architecture — 96 short lessons with quizzes.

This course is built on the [shared course shell](https://github.com/learn-with-will/course-shell) and published as part of the [Learn with Will learning portal](https://learn-with-will.github.io).

```text
course.json                    Metadata, brand colors, search examples, and course config
content/topics.json            The 11 topics that organize the course
content/lessons/*.md           96 bite-sized lessons (3-5 minutes each)
content/legacy.json            Mapping from the 24 old lessons to the replacement bites
quiz/questions.json            156 interactive questions across all topics
.github/workflows/deploy.yml   GitHub Pages deployment via shared course shell workflow
```

## Preview and Validate Locally

From the `course-shell` directory:

```bash
npm run dev -- ../aws
npm run validate -- ../aws --strict
```
