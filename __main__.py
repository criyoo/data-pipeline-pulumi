import pulumi
import pulumi_aws as aws
from typing import Dict, Any
import os
import json

# Import our modules
from modules.s3 import create_s3_buckets
from modules.iam import create_iam_resources
from modules.lambda_function import create_lambda_function

# Configuration
config = pulumi.Config()
project_name = config.require("project_name")
environment = config.require("environment")
lambda_timeout = config.get_int("lambda_timeout") or 300
lambda_memory_size = config.get_int("lambda_memory_size") or 128

# Create IAM resources first
iam_resources = create_iam_resources(
    project_name=project_name,
    environment=environment
)

# Create S3 buckets (without Lambda integration initially)
s3_buckets = create_s3_buckets(
    project_name=project_name,
    environment=environment
)

# Create Lambda function
lambda_resources = create_lambda_function(
    project_name=project_name,
    environment=environment,
    lambda_role_arn=iam_resources["lambda_role"].arn,
    raw_data_bucket_name=s3_buckets["raw_data_bucket"].bucket,
    processed_data_bucket_name=s3_buckets["processed_data_bucket"].bucket,
    raw_data_bucket_arn=s3_buckets["raw_data_bucket"].arn,
    lambda_timeout=lambda_timeout,
    lambda_memory_size=lambda_memory_size
)

# Create S3 notification after Lambda is ready
s3_notification = aws.s3.BucketNotification(
    f"{project_name}-{environment}-s3-notification",
    bucket=s3_buckets["raw_data_bucket"].id,
    lambda_functions=[aws.s3.BucketNotificationLambdaFunctionArgs(
        lambda_function_arn=lambda_resources["lambda_function"].arn,
        events=["s3:ObjectCreated:*"],
        filter_prefix="",
        filter_suffix=".json"
    )],
    opts=pulumi.ResourceOptions(depends_on=[lambda_resources["lambda_permission"]])
)

# Create CloudWatch Log Group
lambda_log_group = aws.cloudwatch.LogGroup(
    f"{project_name}-{environment}-lambda-logs",
    name=f"/aws/lambda/{project_name}-{environment}-data-processor",
    retention_in_days=14,
    tags={
        "Name": f"{project_name}-{environment}-lambda-logs",
        "Environment": environment,
        "Project": project_name
    }
)

# Export outputs
pulumi.export("raw_data_bucket_name", s3_buckets["raw_data_bucket"].bucket)
pulumi.export("processed_data_bucket_name", s3_buckets["processed_data_bucket"].bucket)
pulumi.export("lambda_function_name", lambda_resources["lambda_function"].name)
pulumi.export("lambda_role_arn", iam_resources["lambda_role"].arn)
