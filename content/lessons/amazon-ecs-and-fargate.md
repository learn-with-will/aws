---
slug: amazon-ecs-and-fargate
title: "Amazon ECS and Fargate"
topic: containers
kind: task
summary: "Run the café image on Fargate: a cluster, a task definition with two roles, a service that keeps two tasks behind the ALB, and the Express Mode shortcut."
goal: "Explain clusters, task definitions, tasks and services, tell the task execution role from the task role, and run the café API on Fargate behind an ALB."
requires: [amazon-ecr, application-load-balancers, iam-roles]
api: ["aws ecs register-task-definition", "aws ecs create-service", "aws ecs create-express-gateway-service"]
aliases: []
tags: [ecs, fargate, containers, task-definition, alb]
related: [amazon-ecr, containers-on-aws, application-load-balancers, roles-for-ec2]
---
## Why you need it

> **Key idea:** ECS does for containers what an **Auto Scaling group** did for instances: it **keeps the count** and **replaces** failures.

Lesson 14.2 pushed `cafe-api:1.0.0` to ECR. Now the café wants two copies running in two zones
behind `cafe-alb`, restarted if they crash, and updated without downtime when `1.0.1` arrives. In
chapter 7 a launch template and an Auto Scaling group did this for EC2 instances. With containers,
**Amazon ECS** does it, and **Fargate** supplies the CPU and memory.

## The four parts

> **Key idea:** a **task definition** describes containers; a **task** runs one; a **service** keeps tasks running in a **cluster**.

| Part | Like in chapter 7 | The café's |
|---|---|---|
| Cluster | A place to group things | `cafe-cluster` |
| Task definition | Launch template | `cafe-api` (revisions 1, 2…) |
| Task | One instance | One running copy |
| Service | Auto Scaling group | `cafe-api-svc` |

- A **cluster** groups tasks and services. On Fargate it's just a name: there are no machines in it.
- A **task definition** is a JSON blueprint: which image, how much CPU and memory, which ports,
  where logs go, which roles. Each change registers a new **revision** (`cafe-api:2`, `cafe-api:3`).
- A **task** is one running copy of a task definition.
- A **service** keeps a **desired count** of tasks running, replaces any that stop, registers them
  with a target group, and rolls out new revisions a few tasks at a time.

## Two roles

> **Key idea:** the **task execution role** is for **ECS** (pull the image, write logs); the **task role** is for **your code**.

A task definition names two different roles, and mixing them up is the classic ECS mistake:

- The **task execution role** lets the ECS agent on Fargate **start** the task: pull the image from
  ECR and send the container's output to CloudWatch Logs. The AWS managed policy
  `AmazonECSTaskExecutionRolePolicy` covers this. Your code never sees these credentials.
- The **task role** is what the **API's own code** gets, like the instance profile in lesson 12.2.
  If the API reads menu photos from S3, the task role allows `s3:GetObject`; nothing else does.

Both roles trust the service principal `ecs-tasks.amazonaws.com`. The café's are
`cafe-task-exec-role` and `cafe-task-role`.

## Networking on Fargate

> **Key idea:** every Fargate task gets its **own network interface** and IP address, so the target group uses target type **ip**.

Fargate tasks always use the `awsvpc` network mode: each task gets its own elastic network
interface, private IP address and security groups, as if it were a small instance. Two things follow:

- The ALB's target group must use **target type `ip`**, not `instance`.
- To pull its image, a task needs a route to ECR: a public IP address in a public subnet (used
  here, in the default VPC), a NAT gateway, or VPC endpoints for ECR (lesson 11.5).

## Try it

You need lesson 14.2's image and the AWS CLI. **Cost:** Fargate charges per second for each task's
CPU and memory, and the load balancer and the tasks' public IPv4 addresses by the hour. Finish and
clean up in one session.

**Step 1. The network, as in lesson 7.2.** The API now listens on 8080:

```bash
export AWS_REGION=eu-west-1
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
VPC=$(aws ec2 describe-vpcs --filters Name=is-default,Values=true \
  --query 'Vpcs[0].VpcId' --output text)
SUBNETS=$(aws ec2 describe-subnets \
  --filters Name=vpc-id,Values="$VPC" Name=default-for-az,Values=true \
  --query 'sort_by(Subnets,&AvailabilityZone)[0:2].SubnetId' --output text)
read -r SUBNET_A SUBNET_B <<< "$SUBNETS"
TAGS='ResourceType=security-group,Tags=[{Key=Project,Value=cafe}]'
ALB_SG=$(aws ec2 create-security-group --group-name cafe-alb-sg --description "Cafe ALB" \
  --vpc-id "$VPC" --tag-specifications "$TAGS" --query GroupId --output text)
aws ec2 authorize-security-group-ingress --group-id "$ALB_SG" \
  --protocol tcp --port 80 --cidr 0.0.0.0/0
API_SG=$(aws ec2 create-security-group --group-name cafe-api-sg --description "Cafe API" \
  --vpc-id "$VPC" --tag-specifications "$TAGS" --query GroupId --output text)
aws ec2 authorize-security-group-ingress --group-id "$API_SG" \
  --protocol tcp --port 8080 --source-group "$ALB_SG"
```

**Step 2. The load balancer, with an `ip` target group.**

```bash
TG=$(aws elbv2 create-target-group --name cafe-api-tg --protocol HTTP --port 8080 \
  --vpc-id "$VPC" --target-type ip --health-check-path /health \
  --tags Key=Project,Value=cafe --query 'TargetGroups[0].TargetGroupArn' --output text)
ALB=$(aws elbv2 create-load-balancer --name cafe-alb \
  --subnets "$SUBNET_A" "$SUBNET_B" --security-groups "$ALB_SG" \
  --tags Key=Project,Value=cafe --query 'LoadBalancers[0].LoadBalancerArn' --output text)
aws elbv2 create-listener --load-balancer-arn "$ALB" --protocol HTTP --port 80 \
  --default-actions Type=forward,TargetGroupArn="$TG"
```

**Step 3. The two roles and a log group.** Save `ecs-trust.json`, a trust policy like lesson 4.4's
with `ecs-tasks.amazonaws.com` as the service principal. The task role gets no permissions yet:

```bash
aws iam create-role --role-name cafe-task-exec-role \
  --assume-role-policy-document file://ecs-trust.json
aws iam attach-role-policy --role-name cafe-task-exec-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy
aws iam create-role --role-name cafe-task-role \
  --assume-role-policy-document file://ecs-trust.json
aws logs create-log-group --log-group-name /ecs/cafe-api
```

**Step 4. The task definition.** Save it with `ACCOUNT_ID` as a placeholder, as in lesson 5.3:

```json
// cafe-ecs/taskdef.json
{
  "family": "cafe-api",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "256",
  "memory": "512",
  "executionRoleArn": "arn:aws:iam::ACCOUNT_ID:role/cafe-task-exec-role",
  "taskRoleArn": "arn:aws:iam::ACCOUNT_ID:role/cafe-task-role",
  "containerDefinitions": [{
    "name": "api",
    "image": "ACCOUNT_ID.dkr.ecr.eu-west-1.amazonaws.com/cafe-api:1.0.0",
    "portMappings": [{ "containerPort": 8080 }],
    "logConfiguration": { "logDriver": "awslogs", "options": {
      "awslogs-group": "/ecs/cafe-api", "awslogs-region": "eu-west-1",
      "awslogs-stream-prefix": "api" } }
  }]
}
```

`"cpu": "256"` is a quarter of a vCPU, the smallest Fargate size, and 512 MiB is the smallest
memory that goes with it.

**Step 5. Register it, then create the cluster and the service.**

```bash
sed "s/ACCOUNT_ID/$ACCOUNT_ID/g" taskdef.json > taskdef-live.json
aws ecs register-task-definition --cli-input-json file://taskdef-live.json
aws ecs create-cluster --cluster-name cafe-cluster --tags key=Project,value=cafe
aws ecs create-service --cluster cafe-cluster --service-name cafe-api-svc \
  --task-definition cafe-api --desired-count 2 --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[$SUBNET_A,$SUBNET_B],securityGroups=[$API_SG],assignPublicIp=ENABLED}" \
  --load-balancers "targetGroupArn=$TG,containerName=api,containerPort=8080" \
  --tags key=Project,value=cafe
aws ecs wait services-stable --cluster cafe-cluster --services cafe-api-svc
```

**Step 6. Check.**

```bash
DNS=$(aws elbv2 describe-load-balancers --load-balancer-arns "$ALB" \
  --query 'LoadBalancers[0].DNSName' --output text)
curl "http://$DNS/menu"
aws logs tail /ecs/cafe-api --since 10m
```

The menu comes back through the ALB. In the ECS console, the service shows two running tasks;
stop one, and the service starts a replacement. Notice that ECS writes tags as `key=…,value=…`
in lower case, unlike most AWS services.

**Step 7. Clean up.** Scale to zero and delete the service and cluster, then the load balancer,
the roles, the log group and the security groups:

```bash
aws ecs update-service --cluster cafe-cluster --service cafe-api-svc --desired-count 0
aws ecs delete-service --cluster cafe-cluster --service cafe-api-svc --force
aws ecs wait services-inactive --cluster cafe-cluster --services cafe-api-svc
aws ecs delete-cluster --cluster cafe-cluster
aws elbv2 delete-load-balancer --load-balancer-arn "$ALB"
aws elbv2 wait load-balancers-deleted --load-balancer-arns "$ALB"
aws elbv2 delete-target-group --target-group-arn "$TG"
aws iam detach-role-policy --role-name cafe-task-exec-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy
aws iam delete-role --role-name cafe-task-exec-role
aws iam delete-role --role-name cafe-task-role
aws logs delete-log-group --log-group-name /ecs/cafe-api
aws ec2 delete-security-group --group-id "$API_SG"
aws ec2 delete-security-group --group-id "$ALB_SG"
```

If a security group still reports a dependency, the tasks' network interfaces are still being
removed; try again a minute later.

## The Express Mode shortcut

> **Key idea:** **one command** creates the service, an HTTPS load balancer and auto scaling.

Steps 1, 2 and 5 are what **ECS Express Mode** does for you. It needs the task execution role,
the image, and an **infrastructure role** that ECS uses to create resources; AWS's Express Mode
guide creates it with this AWS managed policy:

```text
AmazonECSInfrastructureRoleforExpressGatewayServices
```

Then one command builds it all:

```bash
aws ecs create-express-gateway-service \
  --service-name cafe-api \
  --primary-container "{\"image\":\"$ACCOUNT_ID.dkr.ecr.eu-west-1.amazonaws.com/cafe-api:1.0.0\",\"containerPort\":8080}" \
  --execution-role-arn "arn:aws:iam::$ACCOUNT_ID:role/cafe-task-exec-role" \
  --infrastructure-role-arn "arn:aws:iam::$ACCOUNT_ID:role/cafe-express-infra-role" \
  --health-check-path /health \
  --monitor-resources
```

The service gets its own HTTPS address, and every resource appears in your account, where you can
change it later. Use it when the defaults suit you; build by hand when you need to control each part.

> **You might think:** "The task role lets ECS pull the image."
>
> **Actually:** pulling the image and writing logs use the **task execution role**. The task role
> is only for the code inside the container.

## Common mistakes

- **`instance` as the target type.** Fargate tasks register by IP address.
- **No way out to ECR.** A task in a private subnet without a NAT gateway or ECR endpoints can't
  pull its image and stops.
- **Permissions on the wrong role.** S3 access goes on the task role, ECR and logs on the execution
  role.
- **Forgetting the log group.** The `awslogs` driver doesn't create it unless told to, and then the
  execution role needs `logs:CreateLogGroup`.
- **Leaving tasks running.** Fargate charges for every second a task runs.

## Recap

- A task definition describes containers; a service keeps a desired count of tasks in a cluster.
- The task execution role starts the task; the task role is for your code.
- Fargate tasks have their own network interfaces, so ALB target groups use type `ip`.
- ECS Express Mode creates a service, an HTTPS load balancer and scaling from one command.

**You now know how to run the café's container on AWS.** Next, lesson 14.4 looks at the other
orchestrator: Amazon EKS.
