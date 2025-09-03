# Ikerian AWS Data Pipeline - Pulumi Version

A production-ready, end-to-end AWS data pipeline for processing retinal imaging data with automated infrastructure management using **Pulumi**. This is a complete recreation of the original Terraform infrastructure using Pulumi's Python SDK.

## 🚀 Quick Start

```bash
# Clone and navigate
cd backups/ikerian-pulumi

# Initialize and deploy development environment
make dev-init
make dev-preview
make dev-up
```

## 📋 Overview

This project implements a serverless data pipeline that:
- **Ingests** JSON data from S3 raw bucket
- **Processes** data using Lambda with comprehensive validation
- **Stores** processed data in S3 processed bucket
- **Monitors** operations via CloudWatch logs
- **Automates** infrastructure with Pulumi

## 🏗️ Architecture

```
S3 Raw Bucket → Lambda Function → S3 Processed Bucket
     ↓              ↓                    ↓
  JSON Upload   Data Validation    Processed Data
  (Trigger)     & Processing      (Structured)
```

## 🛠️ Prerequisites

- **AWS CLI** configured with appropriate permissions
- **Pulumi CLI** >= 3.0.0
- **Python** 3.9+ (for Lambda function and Pulumi)
- **Make** (for simplified commands)
- **jq** (for parsing awscli query output)

## ⚙️ Configuration

Configuration is environment-specific using Pulumi stack configuration:

### Development Environment
```bash
pulumi config set ikerian-pulumi:project_name ikerian
pulumi config set ikerian-pulumi:environment dev
pulumi config set ikerian-pulumi:lambda_timeout 300
pulumi config set ikerian-pulumi:lambda_memory_size 128
```

### Production Environment
```bash
pulumi config set ikerian-pulumi:project_name ikerian
pulumi config set ikerian-pulumi:environment prod
pulumi config set ikerian-pulumi:lambda_timeout 300
pulumi config set ikerian-pulumi:lambda_memory_size 256
```

## 🚀 Deployment

### Using Makefile (Recommended)
```bash
# Development
make dev-init      # Initialize Pulumi for dev
make dev-preview   # Review changes
make dev-up        # Deploy infrastructure

# Production
make prod-init     # Initialize Pulumi for prod
make prod-preview  # Review changes
make prod-up       # Deploy infrastructure
```

### Manual Commands
```bash
# Initialize a new stack
pulumi stack init dev

# Set configuration
pulumi config set aws:region us-east-1
pulumi config set ikerian-pulumi:project_name ikerian
pulumi config set ikerian-pulumi:environment dev

# Preview and deploy
pulumi preview
pulumi up --yes
```

## 📁 Project Structure

```
ikerian-pulumi/
├── Makefile                    # Build automation
├── README.md                   # Project documentation
├── Pulumi.yaml                # Pulumi project configuration
├── requirements.txt            # Python dependencies
├── __main__.py                # Main Pulumi program
├── Pulumi.dev.yaml            # Development environment config
├── Pulumi.prod.yaml           # Production environment config
├── files/
│   ├── lambda/                # Python Lambda code
│   └── s3/                    # Sample data files
└── modules/
    ├── __init__.py            # Python package init
    ├── s3.py                  # S3 bucket configuration
    ├── iam.py                 # IAM roles and policies
    └── lambda_function.py     # Lambda function setup
```

## 🔧 Core Components

### **S3 Buckets**
- **Raw Data**: Stores incoming JSON files
- **Processed Data**: Stores validated and processed data
- **Encryption**: AES256 server-side encryption
- **Versioning**: Enabled for data protection
- **Lifecycle**: Automated storage class transitions

### **Lambda Function**
- **Runtime**: Python 3.9
- **Trigger**: S3 ObjectCreated events
- **Validation**: Comprehensive data validation
- **Processing**: Extracts patient_id and patient_name
- **Error Handling**: Detailed error reporting

### **IAM Security**
- **Least Privilege**: Minimal required permissions
- **Role-Based**: Lambda execution role
- **S3 Access**: Bucket-specific permissions
- **CloudWatch**: Logging permissions

### **Monitoring**
- **CloudWatch Logs**: 14-day retention
- **Structured Logging**: JSON format with context
- **Error Tracking**: Validation failure reporting

## 📊 Data Flow
1. **Upload**: JSON file uploaded to raw bucket
2. **Trigger**: S3 event triggers Lambda function
3. **Validation**: Data validated for structure and content
4. **Processing**: Required fields extracted and cleaned
5. **Storage**: Processed data saved to processed bucket
6. **Logging**: All operations logged to CloudWatch

## 🔍 Data Validation
The pipeline validates:
- **Field Existence**: Required fields present
- **Data Types**: String validation for text fields
- **Content Quality**: Non-empty, non-whitespace values
- **Structure**: List format with valid records

## 🚨 Error Handling
- **Validation Errors**: Detailed error reports stored in S3
- **Processing Failures**: Graceful degradation with logging
- **Infrastructure Issues**: Pulumi state management
- **Monitoring**: CloudWatch alarms and metrics

## 🔒 Security Features
- **Encryption**: S3 server-side encryption (AES256)
- **Access Control**: IAM policies with least privilege
- **Audit Logging**: CloudTrail integration ready

## 📈 Monitoring & Observability
- **CloudWatch Logs**: For centralized logging
- **Metrics**: Lambda execution metrics
- **Alarms**: Error rate monitoring (can be integrated)

## 🔄 Migration from Terraform

This Pulumi implementation is a **1:1 recreation** of the original Terraform infrastructure:

| Terraform Resource | Pulumi Equivalent |
|-------------------|-------------------|
| `aws_s3_bucket` | `aws.s3.Bucket` |
| `aws_s3_bucket_versioning` | `aws.s3.BucketVersioning` |
| `aws_s3_bucket_server_side_encryption_configuration` | `aws.s3.BucketServerSideEncryptionConfiguration` |
| `aws_s3_bucket_public_access_block` | `aws.s3.BucketPublicAccessBlock` |
| `aws_s3_bucket_lifecycle_configuration` | `aws.s3.BucketLifecycleConfiguration` |
| `aws_s3_bucket_notification` | `aws.s3.BucketNotification` |
| `aws_lambda_function` | `aws.lambda_.Function` |
| `aws_lambda_permission` | `aws.lambda_.Permission` |
| `aws_iam_role` | `aws.iam.Role` |
| `aws_iam_policy` | `aws.iam.Policy` |
| `aws_iam_role_policy_attachment` | `aws.iam.RolePolicyAttachment` |
| `aws_cloudwatch_log_group` | `aws.cloudwatch.LogGroup` |

## 🚀 Benefits of Pulumi Version

- **Python Native**: Full Python language support
- **Type Safety**: Better IDE support and error catching
- **Modular Design**: Cleaner separation of concerns
- **Testing**: Easier to write unit tests for infrastructure
- **CI/CD Integration**: Better integration with Python-based CI/CD pipelines

## 🧹 Cleanup

```bash
# Destroy infrastructure
make dev-destroy    # Development
make prod-destroy   # Production

# Clean temporary files
make clean
```

## 📚 Additional Resources

- [Pulumi Documentation](https://www.pulumi.com/docs/)
- [Pulumi AWS Provider](https://www.pulumi.com/registry/packages/aws/)
- [AWS Lambda with Pulumi](https://www.pulumi.com/docs/clouds/aws/guides/serverless/)
- [Pulumi Best Practices](https://www.pulumi.com/docs/guides/best-practices/)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test with `pulumi preview`
5. Submit a pull request

## 📄 License

This project is licensed under the same terms as the original Terraform implementation.
