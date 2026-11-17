---
slug: lambda-permissions-and-execution-roles
title: "Lambda Execution Roles and Permissions"
topic: serverless
kind: technique
summary: "Equip Lambda functions with IAM execution roles to access AWS resources and define trigger policies."
tags: ['execution-role', 'iam', 'permissions', 'security']
related: ['iam-roles-and-sts', 'lambda-execution-and-lifecycle', 'serverless-computing-principles']
---

> **In one line:** Lambda uses execution roles to access AWS services and resource-based policies to authorize triggers.

## The idea
Lambda security operates on two distinct permission vectors that must be configured correctly:

1. **Execution Role (What the function can DO):**
   - An IAM role assumed by the Lambda service when executing your function code.
   - Grants the function permission to interact with other AWS services (such as reading from DynamoDB, writing files to S3, or decrypting secrets in KMS).
   - **Mandatory Basic Permission:** At minimum, every Lambda function requires permissions to write execution logs to Amazon CloudWatch Logs (`logs:CreateLogGroup`, `logs:CreateLogStream`, `logs:PutLogEvents`), packaged in the AWS managed policy **`AWSLambdaBasicExecutionRole`**.
2. **Resource-Based Policy (Who can INVOKE the function):**
   - A policy attached directly to the Lambda function (similar to an S3 bucket policy).
   - Grants external services permission to invoke the function.
   - For example: when you configure Amazon S3 or Amazon API Gateway to trigger Lambda, AWS adds an explicit `lambda:InvokeFunction` permission statement to the function's resource policy.

## See it
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowS3ToInvokeLambda",
      "Effect": "Allow",
      "Principal": {
        "Service": "s3.amazonaws.com"
      },
      "Action": "lambda:InvokeFunction",
      "Resource": "arn:aws:lambda:us-east-1:123456789012:function:ProcessOrderFunction",
      "Condition": {
        "ArnLike": {
          "AWS:SourceArn": "arn:aws:s3:::my-incoming-orders-bucket"
        }
      }
    }
  ]
}
```

```bash
# Grant Amazon S3 permission to invoke your Lambda function
aws lambda add-permission \
  --function-name ProcessOrderFunction \
  --statement-id s3-trigger-permission \
  --action lambda:InvokeFunction \
  --principal s3.amazonaws.com \
  --source-arn arn:aws:s3:::my-incoming-orders-bucket
```

> **Tip:** Always configure the AWSLambdaBasicExecutionRole managed policy to grant permissions for CloudWatch Logs stream creation and log ingestion.

## Go deeper
When a Lambda function is configured to connect to a private Amazon VPC (to reach an RDS database or Redis cluster), its execution role requires the **`AWSLambdaVPCAccessExecutionRole`** policy. This grants Lambda permission to create, attach, and delete Elastic Network Interfaces (`ec2:CreateNetworkInterface`) inside your private subnets.

## Watch out
- Creating a Lambda function without CloudWatch Logs permissions; the function executes blind with zero error logging.
- Granting broad AdministratorAccess to a Lambda execution role violates the principle of least privilege.

## Remember
- An IAM Execution Role grants Lambda permission to access other AWS services.
- AWSLambdaBasicExecutionRole is the minimum policy required for CloudWatch logging.
- Resource-based policies grant external triggers like S3 and API Gateway permission to invoke Lambda.
