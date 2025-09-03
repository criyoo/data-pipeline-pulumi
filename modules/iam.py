import pulumi
import pulumi_aws as aws
from typing import Dict, Any

def create_iam_resources(
    project_name: str,
    environment: str
) -> Dict[str, Any]:
    """
    Create IAM roles and policies for Lambda execution.
    Equivalent to the Terraform IAM module.
    """
    
    # Lambda assume role policy document
    lambda_assume_role_policy = aws.iam.get_policy_document(statements=[aws.iam.GetPolicyDocumentStatementArgs(
        effect="Allow",
        principals=[aws.iam.GetPolicyDocumentStatementPrincipalArgs(
            type="Service",
            identifiers=["lambda.amazonaws.com"]
        )],
        actions=["sts:AssumeRole"]
    )])
    
    # Lambda execution role
    lambda_execution_role = aws.iam.Role(
        f"{project_name}-{environment}-lambda-role",
        name=f"{project_name}-{environment}-lambda-role",
        assume_role_policy=lambda_assume_role_policy.json,
        tags={
            "Name": f"{project_name}-{environment}-lambda-role",
            "Environment": environment,
            "Project": project_name
        }
    )
    
    # Lambda basic execution policy (CloudWatch Logs)
    lambda_basic_policy_attachment = aws.iam.RolePolicyAttachment(
        f"{project_name}-{environment}-lambda-basic",
        role=lambda_execution_role.name,
        policy_arn="arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
    )
    
    # S3 access policy document
    s3_access_policy_doc = aws.iam.get_policy_document(statements=[
        aws.iam.GetPolicyDocumentStatementArgs(
            effect="Allow",
            actions=[
                "s3:GetObject",
                "s3:GetObjectVersion"
            ],
            resources=[
                f"arn:aws:s3:::{project_name}-{environment}-raw-data-*/*"
            ]
        ),
        aws.iam.GetPolicyDocumentStatementArgs(
            effect="Allow",
            actions=[
                "s3:PutObject",
                "s3:PutObjectAcl"
            ],
            resources=[
                f"arn:aws:s3:::{project_name}-{environment}-processed-data-*/*"
            ]
        ),
        aws.iam.GetPolicyDocumentStatementArgs(
            effect="Allow",
            actions=[
                "s3:ListBucket"
            ],
            resources=[
                f"arn:aws:s3:::{project_name}-{environment}-raw-data-*",
                f"arn:aws:s3:::{project_name}-{environment}-processed-data-*"
            ]
        )
    ])
    
    # S3 access policy
    s3_access_policy = aws.iam.Policy(
        f"{project_name}-{environment}-s3-access-policy",
        name=f"{project_name}-{environment}-s3-access-policy",
        description="Policy for Lambda to access S3 buckets",
        policy=s3_access_policy_doc.json
    )
    
    # Attach S3 access policy to Lambda role
    lambda_s3_access_policy_attachment = aws.iam.RolePolicyAttachment(
        f"{project_name}-{environment}-lambda-s3-access",
        role=lambda_execution_role.name,
        policy_arn=s3_access_policy.arn
    )
    
    # CloudWatch Logs policy document
    cloudwatch_logs_policy_doc = aws.iam.get_policy_document(statements=[aws.iam.GetPolicyDocumentStatementArgs(
        effect="Allow",
        actions=[
            "logs:CreateLogGroup",
            "logs:CreateLogStream",
            "logs:PutLogEvents",
            "logs:DescribeLogGroups",
            "logs:DescribeLogStreams"
        ],
        resources=[
            "arn:aws:logs:*:*:*"
        ]
    )])
    
    # CloudWatch Logs policy
    cloudwatch_logs_policy = aws.iam.Policy(
        f"{project_name}-{environment}-cloudwatch-logs-policy",
        name=f"{project_name}-{environment}-cloudwatch-logs-policy",
        description="Policy for Lambda to write to CloudWatch Logs",
        policy=cloudwatch_logs_policy_doc.json
    )
    
    # Attach CloudWatch Logs policy to Lambda role
    lambda_cloudwatch_logs_policy_attachment = aws.iam.RolePolicyAttachment(
        f"{project_name}-{environment}-lambda-cloudwatch-logs",
        role=lambda_execution_role.name,
        policy_arn=cloudwatch_logs_policy.arn
    )
    
    return {
        "lambda_role": lambda_execution_role
    }
