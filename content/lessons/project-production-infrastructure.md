---
slug: project-production-infrastructure
title: "Project: the café's production infrastructure"
topic: architecture
kind: build
summary: "The final project, part 1: lesson 13.3's ordering app as one CloudFormation stack, cafe-prod, with a Multi-AZ database, then a failover and a new release."
goal: "Describe the café's network, data and app as nested CloudFormation stacks, deploy them with one script, and test a database failover and a rolling release."
requires: [project-ordering-app, cloudformation-stacks, high-availability]
api: ["aws cloudformation package", "aws cloudformation deploy", "aws rds reboot-db-instance"]
aliases: []
tags: [project, cloudformation, nested-stacks, multi-az, auto-scaling, production]
related: [project-ordering-app, cloudformation-stacks, high-availability, project-cafe-in-production]
---
## What you'll build

Lesson 13.3 built the café's ordering app with about a hundred CLI commands. Production deserves
better: every part written down, reviewed, and rebuilt the same way each time (chapter 18). This
project turns the app into one stack, **`cafe-prod`**, made of three **nested stacks**:

```flow
root: cafe-prod | root stack @primary
net: Network | VPC, NAT, security groups @neutral
data: Data | cafe-db Multi-AZ, photos @green
app: App | ALB, cafe-api-asg @blue
root -> net: subnets, groups
root -> data: endpoint, secret
root -> app: everything it needs
```

- **Network:** lesson 13.3's VPC, subnets, NAT gateway, S3 endpoint and security groups.
- **Data:** PostgreSQL on RDS, now **Multi-AZ** (lesson 23.1); the photos bucket; the shop's name.
- **App:** the role, launch template, load balancer and Auto Scaling group. A new release
  replaces the instances one by one with an **instance refresh**.

Lesson 24.4 adds CloudFront, alarms, backups and a pipeline, and reviews the result.

**Cost:** the same parts as lesson 13.3, with a standby database on top. Build it and lesson 24.4
on the same day, and run 24.4's clean-up at the end.

## Steps

You need the AWS CLI signed in as your administrative user, Node.js 24, and the `cafe-api` folder
from lesson 13.3 (`server.js`, `routes.js`, `db.js`, `package.json`, `eu-west-1-bundle.pem`).
Lesson 13.3's resources must be deleted: the names would clash.

**Step 1. The release bucket,** for releases and packaged templates, named as in lesson 19.2.
The templates go in a new folder, `cafe-api/infra`:

```bash
export AWS_REGION=eu-west-1
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
aws s3 mb "s3://cafe-release-$ACCOUNT_ID"
aws s3api put-bucket-tagging --bucket "cafe-release-$ACCOUNT_ID" \
  --tagging 'TagSet=[{Key=Project,Value=cafe}]'
mkdir -p infra
```

**Step 2. The network:** lesson 13.3's steps 2–4 as resources. `!GetAZs` lists the Region's zones:

```yaml
# infra/network.yaml (part 1 of 4)
AWSTemplateFormatVersion: "2010-09-09"
Resources:
  Vpc:
    Type: AWS::EC2::VPC
    Properties: { CidrBlock: 10.0.0.0/16, Tags: [{ Key: Name, Value: cafe-vpc }] }
  Igw:
    Type: AWS::EC2::InternetGateway
  IgwAttach:
    Type: AWS::EC2::VPCGatewayAttachment
    Properties: { VpcId: !Ref Vpc, InternetGatewayId: !Ref Igw }
  PublicA:
    Type: AWS::EC2::Subnet
    Properties: { VpcId: !Ref Vpc, CidrBlock: 10.0.1.0/24, AvailabilityZone: !Select [0, !GetAZs ""] }
  PublicB:
    Type: AWS::EC2::Subnet
    Properties: { VpcId: !Ref Vpc, CidrBlock: 10.0.2.0/24, AvailabilityZone: !Select [1, !GetAZs ""] }
  PrivateA:
    Type: AWS::EC2::Subnet
    Properties: { VpcId: !Ref Vpc, CidrBlock: 10.0.11.0/24, AvailabilityZone: !Select [0, !GetAZs ""] }
  PrivateB:
    Type: AWS::EC2::Subnet
    Properties: { VpcId: !Ref Vpc, CidrBlock: 10.0.12.0/24, AvailabilityZone: !Select [1, !GetAZs ""] }
```

Public subnets route to the internet gateway, private ones to the NAT gateway:

```yaml
# infra/network.yaml (part 2 of 4)
  PublicRt:
    Type: AWS::EC2::RouteTable
    Properties: { VpcId: !Ref Vpc }
  PublicRoute:
    Type: AWS::EC2::Route
    DependsOn: IgwAttach
    Properties: { RouteTableId: !Ref PublicRt, DestinationCidrBlock: 0.0.0.0/0, GatewayId: !Ref Igw }
  PublicRtA:
    Type: AWS::EC2::SubnetRouteTableAssociation
    Properties: { SubnetId: !Ref PublicA, RouteTableId: !Ref PublicRt }
  PublicRtB:
    Type: AWS::EC2::SubnetRouteTableAssociation
    Properties: { SubnetId: !Ref PublicB, RouteTableId: !Ref PublicRt }
  NatIp:
    Type: AWS::EC2::EIP
    Properties: { Domain: vpc }
  Nat:
    Type: AWS::EC2::NatGateway
    Properties: { SubnetId: !Ref PublicA, AllocationId: !GetAtt NatIp.AllocationId }
  PrivateRt:
    Type: AWS::EC2::RouteTable
    Properties: { VpcId: !Ref Vpc }
```

The S3 endpoint and the first security group:

```yaml
# infra/network.yaml (part 3 of 4)
  PrivateRoute:
    Type: AWS::EC2::Route
    Properties: { RouteTableId: !Ref PrivateRt, DestinationCidrBlock: 0.0.0.0/0, NatGatewayId: !Ref Nat }
  PrivateRtA:
    Type: AWS::EC2::SubnetRouteTableAssociation
    Properties: { SubnetId: !Ref PrivateA, RouteTableId: !Ref PrivateRt }
  PrivateRtB:
    Type: AWS::EC2::SubnetRouteTableAssociation
    Properties: { SubnetId: !Ref PrivateB, RouteTableId: !Ref PrivateRt }
  S3Endpoint:
    Type: AWS::EC2::VPCEndpoint
    Properties:
      VpcId: !Ref Vpc
      ServiceName: !Sub com.amazonaws.${AWS::Region}.s3
      VpcEndpointType: Gateway
      RouteTableIds: [!Ref PrivateRt]
  AlbSg:
    Type: AWS::EC2::SecurityGroup
    Properties:
      GroupName: cafe-alb-sg
      GroupDescription: "Cafe ALB: HTTP from anywhere"
      VpcId: !Ref Vpc
      SecurityGroupIngress: [{ IpProtocol: tcp, FromPort: 80, ToPort: 80, CidrIp: 0.0.0.0/0 }]
```

Each group admits only the one before it. Outputs join each pair of subnets into one value:

```yaml
# infra/network.yaml (part 4 of 4)
  ApiSg:
    Type: AWS::EC2::SecurityGroup
    Properties:
      GroupName: cafe-api-sg
      GroupDescription: "Cafe API: HTTP from the ALB only"
      VpcId: !Ref Vpc
      SecurityGroupIngress: [{ IpProtocol: tcp, FromPort: 80, ToPort: 80, SourceSecurityGroupId: !Ref AlbSg }]
  DbSg:
    Type: AWS::EC2::SecurityGroup
    Properties:
      GroupName: cafe-db-sg
      GroupDescription: "Cafe database: PostgreSQL from the API only"
      VpcId: !Ref Vpc
      SecurityGroupIngress: [{ IpProtocol: tcp, FromPort: 5432, ToPort: 5432, SourceSecurityGroupId: !Ref ApiSg }]
Outputs:
  VpcId: { Value: !Ref Vpc }
  PublicSubnets: { Value: !Join [",", [!Ref PublicA, !Ref PublicB]] }
  PrivateSubnets: { Value: !Join [",", [!Ref PrivateA, !Ref PrivateB]] }
  AlbSg: { Value: !Ref AlbSg }
  ApiSg: { Value: !Ref ApiSg }
  DbSg: { Value: !Ref DbSg }
```

**Step 3. The data.** `ManageMasterUserPassword` keeps the password in Secrets Manager (lesson
13.1); `DeletionPolicy: Snapshot` keeps a final snapshot if the stack is deleted:

```yaml
# infra/data.yaml (part 1 of 2)
AWSTemplateFormatVersion: "2010-09-09"
Parameters:
  PrivateSubnets: { Type: "List<AWS::EC2::Subnet::Id>" }
  DbSg: { Type: "AWS::EC2::SecurityGroup::Id" }
Resources:
  DbSubnets:
    Type: AWS::RDS::DBSubnetGroup
    Properties:
      DBSubnetGroupName: cafe-db-subnets
      DBSubnetGroupDescription: "Cafe database: private subnets"
      SubnetIds: !Ref PrivateSubnets
  Db:
    Type: AWS::RDS::DBInstance
    DeletionPolicy: Snapshot
    UpdateReplacePolicy: Snapshot
    Properties:
      DBInstanceIdentifier: cafe-db
      Engine: postgres
      EngineVersion: "18"
      DBInstanceClass: db.t4g.micro
      AllocatedStorage: "20"
      StorageType: gp3
      StorageEncrypted: true
```

```yaml
# infra/data.yaml (part 2 of 2)
      MultiAZ: true
      DBName: cafe
      MasterUsername: cafe_admin
      ManageMasterUserPassword: true
      BackupRetentionPeriod: 7
      DBSubnetGroupName: !Ref DbSubnets
      VPCSecurityGroups: [!Ref DbSg]
      PubliclyAccessible: false
  Photos:
    Type: AWS::S3::Bucket
  ShopName:
    Type: AWS::SSM::Parameter
    Properties: { Name: /cafe/shop-name, Type: String, Value: "Corner Café" }
Outputs:
  DbHost: { Value: !GetAtt Db.Endpoint.Address }
  DbArn: { Value: !GetAtt Db.DBInstanceArn }
  SecretArn: { Value: !GetAtt Db.MasterUserSecret.SecretArn }
  Photos: { Value: !Ref Photos }
  PhotosArn: { Value: !GetAtt Photos.Arn }
  PhotosDomain: { Value: !GetAtt Photos.RegionalDomainName }
```

**Step 4. The app.** The role may read photos, releases and one secret:

```yaml
# infra/app.yaml (part 1 of 5)
AWSTemplateFormatVersion: "2010-09-09"
Parameters:
  VpcId: { Type: "AWS::EC2::VPC::Id" }
  PublicSubnets: { Type: "List<AWS::EC2::Subnet::Id>" }
  PrivateSubnets: { Type: "List<AWS::EC2::Subnet::Id>" }
  AlbSg: { Type: "AWS::EC2::SecurityGroup::Id" }
  ApiSg: { Type: "AWS::EC2::SecurityGroup::Id" }
  DbHost: { Type: String }
  SecretArn: { Type: String }
  Photos: { Type: String }
  ArtifactBucket: { Type: String }
  AppVersion: { Type: String }
Resources:
  ApiRole:
    Type: AWS::IAM::Role
    Properties:
      RoleName: cafe-api-role
      AssumeRolePolicyDocument:
        Version: "2012-10-17"
        Statement:
          - { Effect: Allow, Principal: { Service: ec2.amazonaws.com }, Action: sts:AssumeRole }
      ManagedPolicyArns: [arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore]
```

```yaml
# infra/app.yaml (part 2 of 5)
      Policies:
        - PolicyName: cafe-api-access
          PolicyDocument:
            Version: "2012-10-17"
            Statement:
              - Effect: Allow
                Action: s3:GetObject
                Resource:
                  - !Sub arn:aws:s3:::${Photos}/menu/*
                  - !Sub arn:aws:s3:::${ArtifactBucket}/app/*
              - { Effect: Allow, Action: secretsmanager:GetSecretValue, Resource: !Ref SecretArn }
  ApiProfile:
    Type: AWS::IAM::InstanceProfile
    Properties: { InstanceProfileName: cafe-api-profile, Roles: [!Ref ApiRole] }
  ApiLt:
    Type: AWS::EC2::LaunchTemplate
    Properties:
      LaunchTemplateName: cafe-api-lt
      LaunchTemplateData:
        ImageId: resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64
        InstanceType: t3.micro
        IamInstanceProfile: { Arn: !GetAtt ApiProfile.Arn }
        SecurityGroupIds: [!Ref ApiSg]
```

The start-up script is lesson 13.3's, filled in by `!Sub`. It downloads release `AppVersion`, so
a new version changes the launch template:

```yaml
# infra/app.yaml (part 3 of 5)
        TagSpecifications:
          - { ResourceType: instance, Tags: [{ Key: Name, Value: cafe-api }] }
        UserData:
          Fn::Base64: !Sub |
            #!/bin/bash
            export AWS_REGION=${AWS::Region}
            dnf install -y nodejs24
            mkdir -p /opt/cafe-api && cd /opt/cafe-api
            aws s3 cp s3://${ArtifactBucket}/app/cafe-api-${AppVersion}.tgz - | tar xz
            SHOP=$(aws ssm get-parameter --name /cafe/shop-name --query Parameter.Value --output text)
            cat > /etc/systemd/system/cafe-api.service <<UNIT
            [Service]
            Environment=AWS_REGION=${AWS::Region} PHOTOS=${Photos} PGHOST=${DbHost} PGDATABASE=cafe
            Environment=DB_SECRET_ARN=${SecretArn}
            Environment="SHOP_NAME=$SHOP"
            ExecStart=/usr/bin/node-24 /opt/cafe-api/server.js
            Restart=always
            [Install]
            WantedBy=multi-user.target
            UNIT
            systemctl daemon-reload
            systemctl enable --now cafe-api
```

```yaml
# infra/app.yaml (part 4 of 5)
  Alb:
    Type: AWS::ElasticLoadBalancingV2::LoadBalancer
    Properties: { Name: cafe-alb, Subnets: !Ref PublicSubnets, SecurityGroups: [!Ref AlbSg] }
  Tg:
    Type: AWS::ElasticLoadBalancingV2::TargetGroup
    Properties:
      { Name: cafe-api-tg, VpcId: !Ref VpcId, Protocol: HTTP, Port: 80, HealthCheckPath: /health }
  Listener:
    Type: AWS::ElasticLoadBalancingV2::Listener
    Properties:
      { LoadBalancerArn: !Ref Alb, Port: 80, Protocol: HTTP, DefaultActions: [{ Type: forward, TargetGroupArn: !Ref Tg }] }
  Asg:
    Type: AWS::AutoScaling::AutoScalingGroup
```

The `AutoScalingInstanceRefresh` update policy replaces the instances when the launch template
changes, launching each new one before terminating an old one:

```yaml
# infra/app.yaml (part 5 of 5)
    UpdatePolicy:
      AutoScalingInstanceRefresh:
        Strategy: Rolling
        Preferences: { MinHealthyPercentage: 100, MaxHealthyPercentage: 200, InstanceWarmup: 300 }
    Properties:
      AutoScalingGroupName: cafe-api-asg
      MinSize: "2"
      MaxSize: "4"
      VPCZoneIdentifier: !Ref PrivateSubnets
      TargetGroupARNs: [!Ref Tg]
      HealthCheckType: ELB
      HealthCheckGracePeriod: 300
      LaunchTemplate: { LaunchTemplateId: !Ref ApiLt, Version: !GetAtt ApiLt.LatestVersionNumber }
  CpuTarget:
    Type: AWS::AutoScaling::ScalingPolicy
    Properties:
      AutoScalingGroupName: !Ref Asg
      PolicyType: TargetTrackingScaling
      TargetTrackingConfiguration:
        { PredefinedMetricSpecification: { PredefinedMetricType: ASGAverageCPUUtilization }, TargetValue: 50 }
Outputs:
  Url: { Value: !Sub "http://${Alb.DNSName}" }
  AlbDns: { Value: !GetAtt Alb.DNSName }
  AlbFullName: { Value: !GetAtt Alb.LoadBalancerFullName }
```

**Step 5. The root stack.** Each nested stack's `TemplateURL` is a local file, which
`aws cloudformation package` uploads to S3:

```yaml
# infra/cafe-prod.yaml (part 1 of 2)
AWSTemplateFormatVersion: "2010-09-09"
Parameters:
  ArtifactBucket: { Type: String }
  AppVersion: { Type: String }
Resources:
  Network:
    Type: AWS::CloudFormation::Stack
    Properties: { TemplateURL: network.yaml, Tags: [{ Key: Project, Value: cafe }] }
  Data:
    Type: AWS::CloudFormation::Stack
    Properties:
      TemplateURL: data.yaml
      Tags: [{ Key: Project, Value: cafe }]
      Parameters:
        PrivateSubnets: !GetAtt Network.Outputs.PrivateSubnets
        DbSg: !GetAtt Network.Outputs.DbSg
```

```yaml
# infra/cafe-prod.yaml (part 2 of 2)
  App:
    Type: AWS::CloudFormation::Stack
    Properties:
      TemplateURL: app.yaml
      Tags: [{ Key: Project, Value: cafe }]
      Parameters:
        VpcId: !GetAtt Network.Outputs.VpcId
        PublicSubnets: !GetAtt Network.Outputs.PublicSubnets
        PrivateSubnets: !GetAtt Network.Outputs.PrivateSubnets
        AlbSg: !GetAtt Network.Outputs.AlbSg
        ApiSg: !GetAtt Network.Outputs.ApiSg
        DbHost: !GetAtt Data.Outputs.DbHost
        SecretArn: !GetAtt Data.Outputs.SecretArn
        Photos: !GetAtt Data.Outputs.Photos
        ArtifactBucket: !Ref ArtifactBucket
        AppVersion: !Ref AppVersion
Outputs:
  Url: { Value: !GetAtt App.Outputs.Url }
  Photos: { Value: !GetAtt Data.Outputs.Photos }
```

**Step 6. The deploy script,** `cafe-api/deploy.sh`. Extra `Name=value` arguments become
parameters; `CFN_ROLE_ARN` is for lesson 24.4:

```bash
#!/bin/bash
# deploy.sh VERSION [Parameter=value ...]: package the API and the templates, deploy cafe-prod
set -euo pipefail
VERSION="$1"; shift
export AWS_REGION=eu-west-1
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
RELEASES="cafe-release-$ACCOUNT_ID"
npm ci --omit=dev
tar czf "cafe-api-$VERSION.tgz" server.js routes.js db.js package.json node_modules eu-west-1-bundle.pem
aws s3 cp "cafe-api-$VERSION.tgz" "s3://$RELEASES/app/"
aws cloudformation package --template-file infra/cafe-prod.yaml \
  --s3-bucket "$RELEASES" --s3-prefix templates --output-template-file packaged.yaml
aws cloudformation deploy --template-file packaged.yaml --stack-name cafe-prod \
  --capabilities CAPABILITY_NAMED_IAM --tags Project=cafe --no-fail-on-empty-changeset \
  ${CFN_ROLE_ARN:+--role-arn "$CFN_ROLE_ARN"} \
  --parameter-overrides ArtifactBucket="$RELEASES" AppVersion="$VERSION" "$@"
```

Run it with a version name; it waits for the whole stack, the database taking longest:

```bash
chmod +x deploy.sh
./deploy.sh v1
```

## Check your work

**The app works.** Give the instances five minutes after the stack completes, then use the outputs:

```bash
URL=$(aws cloudformation describe-stacks --stack-name cafe-prod \
  --query "Stacks[0].Outputs[?OutputKey=='Url'].OutputValue" --output text)
PHOTOS=$(aws cloudformation describe-stacks --stack-name cafe-prod \
  --query "Stacks[0].Outputs[?OutputKey=='Photos'].OutputValue" --output text)
aws s3 cp latte.jpg "s3://$PHOTOS/menu/latte.jpg"
curl "$URL/menu"
curl -X POST "$URL/orders" -d '{"item":"latte","qty":2,"table":4}'
curl -o check.jpg -w '%{http_code} %{content_type}\n' "$URL/photos/latte.jpg"
```

The menu shows `"shop":"Corner Café"`, the order comes back with its price, and the photo answers
`200 image/jpeg`. In the CloudFormation console, `cafe-prod` lists its three nested stacks.

**It survives a database failover.** Note the two zones, force a failover, and look again:

```bash
aws rds describe-db-instances --db-instance-identifier cafe-db \
  --query 'DBInstances[0].[AvailabilityZone,SecondaryAvailabilityZone]' --output text
aws rds reboot-db-instance --db-instance-identifier cafe-db --force-failover
aws rds wait db-instance-available --db-instance-identifier cafe-db
curl -X POST "$URL/orders" -d '{"item":"tea","qty":1,"table":2}'
```

Run the first command again: the zones have swapped, but the endpoint name didn't change. Orders
may fail for a minute or two during the failover, then work again with no deployment.

**A new release rolls out.** Change the price of a latte in `routes.js`, then deploy again:

```bash
./deploy.sh v2
aws autoscaling describe-instance-refreshes --auto-scaling-group-name cafe-api-asg \
  --query 'InstanceRefreshes[0].[Status,PercentageComplete]' --output text
```

The stack update includes the refresh, so when `deploy` returns, the second command prints
`Successful 100`. Meanwhile
`curl "$URL/menu"` kept answering: two healthy instances were always in service.

**If something fails:**

- The stack rolls back: the console's **Events** tab of the failed nested stack names the
  resource and the reason. A stack that failed on its first create must be deleted before you try
  again.
- Targets stay `unhealthy`: lesson 13.3's checks apply; the start-up log is
  `/var/log/cloud-init-output.log`, and the release name in it must match a file in the bucket.

Keep the stack for lesson 24.4. If you stop here, run 24.4's clean-up and ignore errors about
parts you haven't built.

## Recap

- Nested stacks split production into network, data and app; the root stack wires their outputs
  together.
- `aws cloudformation package` uploads local templates; `deploy` creates or updates the whole tree.
- A Multi-AZ database fails over to its standby behind the same endpoint.
- An `AutoScalingInstanceRefresh` update policy rolls a new release out with no downtime.
- One script builds production the same way every time, from your computer or a pipeline.

**You've built the café's production infrastructure as code.** Next, lesson 24.4 puts CloudFront,
alarms, backups and a deployment pipeline on top, and reviews it against the six pillars.
