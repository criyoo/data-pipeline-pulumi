import pulumi
import pulumi_aws as aws
from typing import Dict, Any
import os
import zipfile
import tempfile

def create_lambda_function(
    project_name: str,
    environment: str,
    lambda_role_arn: str,
    raw_data_bucket_name: str,
    processed_data_bucket_name: str,
    raw_data_bucket_arn: str,
    lambda_timeout: int = 300,
    lambda_memory_size: int = 128
) -> Dict[str, Any]:
    """
    Create Lambda function for data processing.
    Equivalent to the Terraform Lambda module.
    """
    
    # Create ZIP file for Lambda function
    lambda_zip_path = create_lambda_zip(project_name, environment)
    
    # Lambda Function
    lambda_function = aws.lambda_.Function(
        f"{project_name}-{environment}-data-processor",
        code=pulumi.AssetArchive({
            ".": pulumi.FileAsset(lambda_zip_path)
        }),
        name=f"{project_name}-{environment}-data-processor",
        role=lambda_role_arn,
        handler="ikerian_data_processor.lambda_handler",
        runtime="python3.9",
        timeout=lambda_timeout,
        memory_size=lambda_memory_size,
        environment=aws.lambda_.FunctionEnvironmentArgs(
            variables={
                "RAW_DATA_BUCKET": raw_data_bucket_name,
                "PROCESSED_DATA_BUCKET": processed_data_bucket_name
            }
        ),
        tags={
            "Name": f"{project_name}-{environment}-data-processor",
            "Environment": environment,
            "Project": project_name
        }
    )
    
    # Permission for S3 to Trigger Lambda Function
    lambda_permission = aws.lambda_.Permission(
        f"{project_name}-{environment}-s3-trigger",
        statement_id="AllowS3Invoke",
        action="lambda:InvokeFunction",
        function=lambda_function.name,
        principal="s3.amazonaws.com",
        source_arn=raw_data_bucket_arn
    )
    
    return {
        "lambda_function": lambda_function,
        "lambda_permission": lambda_permission
    }

def create_lambda_zip(project_name: str, environment: str) -> str:
    """
    Create a ZIP file containing the Lambda function code.
    Equivalent to the Terraform archive_file data source.
    """
    
    # Path to the Lambda function source code
    lambda_source_path = os.path.join(os.path.dirname(__file__), "..", "files", "lambda", "ikerian_data_processor.py")
    
    # Create a temporary ZIP file
    temp_dir = tempfile.mkdtemp()
    zip_path = os.path.join(temp_dir, "lambda_function.zip")
    
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # Add the Python file to the ZIP
        if os.path.exists(lambda_source_path):
            zipf.write(lambda_source_path, "ikerian_data_processor.py")
        else:
            # If the source file doesn't exist, create a placeholder
            placeholder_code = '''
import json
import boto3
import logging
from datetime import datetime
import os

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize AWS clients
s3_client = boto3.client('s3')

def lambda_handler(event, context):
    """
    Lambda function to process JSON data from raw bucket and store processed data.
    """
    try:
        # Get bucket names from environment variables
        raw_bucket = os.environ['RAW_DATA_BUCKET']
        processed_bucket = os.environ['PROCESSED_DATA_BUCKET']
        
        logger.info(f"Starting data processing from {raw_bucket} to {processed_bucket}")
        
        # Get the S3 object key from the event
        s3_key = event['Records'][0]['s3']['object']['key']
        logger.info(f"Processing file: {s3_key}")
        
        # Read JSON data from raw bucket
        response = s3_client.get_object(Bucket=raw_bucket, Key=s3_key)
        raw_data = json.loads(response['Body'].read().decode('utf-8'))
        
        logger.info(f"Successfully read {len(raw_data)} records from raw data")
        
        # Process data (extract patient_id and patient_name)
        processed_data = []
        for record in raw_data:
            if isinstance(record, dict) and 'patient_id' in record and 'patient_name' in record:
                processed_data.append({
                    'patient_id': record['patient_id'].strip(),
                    'patient_name': record['patient_name'].strip()
                })
        
        logger.info(f"Successfully processed {len(processed_data)} records")
        
        # Generate output filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_key = f"processed_data_{timestamp}.json"
        
        # Write processed data to processed bucket
        s3_client.put_object(
            Bucket=processed_bucket,
            Key=output_key,
            Body=json.dumps(processed_data, indent=2),
            ContentType='application/json'
        )
        
        logger.info(f"Successfully wrote processed data to {processed_bucket}/{output_key}")
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Data processing completed successfully',
                'input_records': len(raw_data),
                'processed_records': len(processed_data),
                'output_file': output_key
            })
        }
        
    except Exception as e:
        logger.error(f"Error processing data: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'message': 'Error processing data',
                'error': str(e)
            })
        }
'''
            zipf.writestr("ikerian_data_processor.py", placeholder_code)
    
    return zip_path
