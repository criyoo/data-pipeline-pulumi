import pulumi
import pulumi_aws as aws
from typing import Dict, Any
import os

def create_s3_buckets(
    project_name: str,
    environment: str
) -> Dict[str, Any]:
    """
    Create S3 buckets for raw and processed data with all configurations.
    Equivalent to the Terraform S3 module.
    S3 event notifications are handled separately in the main program.
    """
    
    # Create raw data bucket
    raw_data_bucket = aws.s3.Bucket(
        f"{project_name}-{environment}-raw-data",
        bucket_prefix=f"{project_name}-{environment}-raw-data-",
        tags={
            "Name": "raw_data_bucket",
            "Environment": environment,
            "Project": project_name
        }
    )
    
    # Create processed data bucket
    processed_data_bucket = aws.s3.Bucket(
        f"{project_name}-{environment}-processed-data",
        bucket_prefix=f"{project_name}-{environment}-processed-data-",
        tags={
            "Name": "processed_data_bucket",
            "Environment": environment,
            "Project": project_name
        }
    )
    
    # Enable versioning for both buckets
    raw_versioning = aws.s3.BucketVersioning(
        f"{project_name}-{environment}-raw-versioning",
        bucket=raw_data_bucket.id,
        versioning_configuration=aws.s3.BucketVersioningVersioningConfigurationArgs(
            status="Enabled"
        )
    )
    
    processed_versioning = aws.s3.BucketVersioning(
        f"{project_name}-{environment}-processed-versioning",
        bucket=processed_data_bucket.id,
        versioning_configuration=aws.s3.BucketVersioningVersioningConfigurationArgs(
            status="Enabled"
        )
    )
    
    # Enable server-side encryption for both buckets
    raw_encryption = aws.s3.BucketServerSideEncryptionConfiguration(
        f"{project_name}-{environment}-raw-encryption",
        bucket=raw_data_bucket.id,
        rules=[aws.s3.BucketServerSideEncryptionConfigurationRuleArgs(
            apply_server_side_encryption_by_default=aws.s3.BucketServerSideEncryptionConfigurationRuleApplyServerSideEncryptionByDefaultArgs(
                sse_algorithm="AES256"
            )
        )]
    )
    
    processed_encryption = aws.s3.BucketServerSideEncryptionConfiguration(
        f"{project_name}-{environment}-processed-encryption",
        bucket=processed_data_bucket.id,
        rules=[aws.s3.BucketServerSideEncryptionConfigurationRuleArgs(
            apply_server_side_encryption_by_default=aws.s3.BucketServerSideEncryptionConfigurationRuleApplyServerSideEncryptionByDefaultArgs(
                sse_algorithm="AES256"
            )
        )]
    )
    
    # Block public access for both buckets
    raw_public_access_block = aws.s3.BucketPublicAccessBlock(
        f"{project_name}-{environment}-raw-public-access-block",
        bucket=raw_data_bucket.id,
        block_public_acls=True,
        block_public_policy=True,
        ignore_public_acls=True,
        restrict_public_buckets=True
    )
    
    processed_public_access_block = aws.s3.BucketPublicAccessBlock(
        f"{project_name}-{environment}-processed-public-access-block",
        bucket=processed_data_bucket.id,
        block_public_acls=True,
        block_public_policy=True,
        ignore_public_acls=True,
        restrict_public_buckets=True
    )
    
    # Lifecycle configuration for both buckets
    raw_lifecycle = aws.s3.BucketLifecycleConfiguration(
        f"{project_name}-{environment}-raw-lifecycle",
        bucket=raw_data_bucket.id,
        rules=[aws.s3.BucketLifecycleConfigurationRuleArgs(
            id=f"raw_data_bucket_lifecycle",
            status="Enabled",
            filter=aws.s3.BucketLifecycleConfigurationRuleFilterArgs(
                prefix=""
            ),
            transitions=[
                aws.s3.BucketLifecycleConfigurationRuleTransitionArgs(
                    days=30,
                    storage_class="STANDARD_IA"
                ),
                aws.s3.BucketLifecycleConfigurationRuleTransitionArgs(
                    days=90,
                    storage_class="GLACIER"
                )
            ],
            expiration=aws.s3.BucketLifecycleConfigurationRuleExpirationArgs(
                days=365
            )
        )]
    )
    
    processed_lifecycle = aws.s3.BucketLifecycleConfiguration(
        f"{project_name}-{environment}-processed-lifecycle",
        bucket=processed_data_bucket.id,
        rules=[aws.s3.BucketLifecycleConfigurationRuleArgs(
            id=f"processed_data_bucket_lifecycle",
            status="Enabled",
            filter=aws.s3.BucketLifecycleConfigurationRuleFilterArgs(
                prefix=""
            ),
            transitions=[
                aws.s3.BucketLifecycleConfigurationRuleTransitionArgs(
                    days=30,
                    storage_class="STANDARD_IA"
                ),
                aws.s3.BucketLifecycleConfigurationRuleTransitionArgs(
                    days=90,
                    storage_class="GLACIER"
                )
            ],
            expiration=aws.s3.BucketLifecycleConfigurationRuleExpirationArgs(
                days=365
            )
        )]
    )
    
    # S3 event notification is handled in the main program
    # to avoid circular dependencies
    
    # Upload sample data to raw data bucket
    sample_data_path = os.path.join(os.path.dirname(__file__), "..", "files", "s3", "ikerian_sample.json")
    if os.path.exists(sample_data_path):
        with open(sample_data_path, 'r') as f:
            sample_data_content = f.read()
        
        sample_data_object = aws.s3.BucketObject(
            f"{project_name}-{environment}-sample-data",
            bucket=raw_data_bucket.id,
            key="ikerian_sample.json",
            content=sample_data_content,
            content_type="application/json",
            tags={
                "Name": "ikerian-sample-data",
                "Environment": environment,
                "Project": project_name
            }
        )
    
    return {
        "raw_data_bucket": raw_data_bucket,
        "processed_data_bucket": processed_data_bucket
    }
