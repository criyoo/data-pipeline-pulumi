.PHONY: help init dev-init prod-init dev-preview prod-preview dev-up prod-up dev-destroy prod-destroy clean

# Default target
help:
	@echo "Ikerian Pulumi Infrastructure Management"
	@echo ""
	@echo "Available commands:"
	@echo "  dev-init      - Initialize Pulumi for development environment"
	@echo "  prod-init     - Initialize Pulumi for production environment"
	@echo "  dev-preview   - Preview changes for development environment"
	@echo "  prod-preview  - Preview changes for production environment"
	@echo "  dev-up        - Deploy infrastructure for development environment"
	@echo "  prod-up       - Deploy infrastructure for production environment"
	@echo "  dev-destroy   - Destroy development infrastructure"
	@echo "  prod-destroy  - Destroy production infrastructure"
	@echo "  clean         - Clean up temporary files"

# Initialize development environment
dev-init:
	@echo "Initializing Pulumi for development environment..."
	pulumi stack init dev || true
	pulumi config set aws:region us-east-1
	pulumi config set ikerian-pulumi:project_name ikerian
	pulumi config set ikerian-pulumi:environment dev
	pulumi config set ikerian-pulumi:lambda_timeout 300
	pulumi config set ikerian-pulumi:lambda_memory_size 128

# Initialize production environment
prod-init:
	@echo "Initializing Pulumi for production environment..."
	pulumi stack init prod || true
	pulumi config set aws:region us-east-1
	pulumi config set ikerian-pulumi:project_name ikerian
	pulumi config set ikerian-pulumi:environment prod
	pulumi config set ikerian-pulumi:lambda_timeout 300
	pulumi config set ikerian-pulumi:lambda_memory_size 256

# Preview development changes
dev-preview:
	@echo "Previewing changes for development environment..."
	pulumi stack select dev
	pulumi preview

# Preview production changes
prod-preview:
	@echo "Previewing changes for production environment..."
	pulumi stack select prod
	pulumi preview

# Deploy development infrastructure
dev-up:
	@echo "Deploying development infrastructure..."
	pulumi stack select dev
	pulumi up --yes

# Deploy production infrastructure
prod-up:
	@echo "Deploying production infrastructure..."
	pulumi stack select prod
	pulumi up --yes

# Destroy development infrastructure
dev-down:
	@echo "Destroying development infrastructure..."
	pulumi stack select dev
	pulumi destroy --yes

# Destroy production infrastructure
prod-down:
	@echo "Destroying production infrastructure..."
	pulumi stack select prod
	pulumi destroy --yes

# Clean up temporary files
clean:
	@echo "Cleaning up temporary files..."
	find . -name "*.zip" -type f -delete
	find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -type f -delete
