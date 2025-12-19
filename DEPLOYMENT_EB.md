# AWS Elastic Beanstalk Deployment Guide

## Prerequisites

1. Install AWS CLI and EB CLI:
```bash
pip install awscli awsebcli
```

2. Configure AWS credentials:
```bash
aws configure
```

## Step-by-Step Deployment

### 1. Initialize Elastic Beanstalk

```bash
# Navigate to project directory
cd cloudbox-backend

# Initialize EB application
eb init -p python-3.11 cloudbox-api --region us-east-1

# This will create .elasticbeanstalk/configs.yml
```

### 2. Create Environment

```bash
# Create production environment
eb create cloudbox-prod --database.engine postgres --database.username dbadmin

# Or for development
eb create cloudbox-dev
```

### 3. Set Environment Variables

```bash
# Set environment variables
eb setenv \
  SECRET_KEY="your-super-secret-key" \
  AWS_ACCESS_KEY_ID="your-aws-key" \
  AWS_SECRET_ACCESS_KEY="your-aws-secret" \
  S3_BUCKET_NAME="your-bucket-name" \
  FRONTEND_URL="https://your-frontend-url.com"
```

### 4. Deploy Application

```bash
# Deploy current code
eb deploy

# View deployment status
eb status

# Open application in browser
eb open
```

### 5. View Logs

```bash
# View recent logs
eb logs

# Stream logs in real-time
eb logs --stream
```

### 6. Manage Environment

```bash
# SSH into instance
eb ssh

# Terminate environment
eb terminate cloudbox-prod
```

## Configuration Files

Create `.ebextensions/01_packages.config`:

```yaml
packages:
  yum:
    postgresql-devel: []
    gcc: []
```

Create `.ebextensions/02_python.config`:

```yaml
option_settings:
  aws:elasticbeanstalk:container:python:
    WSGIPath: app.main:app
  aws:elasticbeanstalk:application:environment:
    PYTHONPATH: "/var/app/current:$PYTHONPATH"
```

## RDS Database Setup

1. After creating environment with database:
```bash
# Get RDS endpoint
eb printenv

# Update DATABASE_URL
eb setenv DATABASE_URL="postgresql://username:password@endpoint:5432/dbname"
```

2. Connect to RDS and create database:
```bash
# From EC2 instance
eb ssh
psql -h your-rds-endpoint -U dbadmin -d postgres
CREATE DATABASE cloudbox;
```

## S3 Bucket Setup

1. Create S3 bucket:
```bash
aws s3 mb s3://cloudbox-files-prod --region us-east-1
```

2. Set CORS policy:
```bash
aws s3api put-bucket-cors --bucket cloudbox-files-prod --cors-configuration file://cors.json
```

cors.json:
```json
{
  "CORSRules": [
    {
      "AllowedOrigins": ["*"],
      "AllowedMethods": ["GET", "POST", "PUT", "DELETE"],
      "AllowedHeaders": ["*"],
      "MaxAgeSeconds": 3000
    }
  ]
}
```

3. Set public access:
```bash
aws s3api put-bucket-policy --bucket cloudbox-files-prod --policy file://policy.json
```

policy.json:
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "PublicReadGetObject",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::cloudbox-files-prod/*"
    }
  ]
}
```

## Monitoring

```bash
# View health status
eb health

# View environment info
eb status

# View events
eb events --follow
```

## Scaling

Update `.ebextensions/03_scaling.config`:

```yaml
option_settings:
  aws:autoscaling:asg:
    MinSize: 1
    MaxSize: 4
  aws:autoscaling:trigger:
    MeasureName: CPUUtilization
    Statistic: Average
    Unit: Percent
    UpperThreshold: 80
    LowerThreshold: 20
```

## Custom Domain

1. In AWS Console → Elastic Beanstalk → Your Environment
2. Configuration → Load Balancer → Add Listener (HTTPS)
3. Add SSL certificate from ACM
4. Update Route 53 with CNAME record

## Troubleshooting

```bash
# View detailed logs
eb logs --all

# Check environment variables
eb printenv

# Rebuild environment
eb rebuild
```
