#!/usr/bin/env python3
"""
Step 2: Configure AgentCore Runtime
Configures the AgentCore Runtime with Navigation Equipment Manuals MCP server settings
"""
import sys
import json
import boto3
from pathlib import Path
from bedrock_agentcore_starter_toolkit.notebook import Runtime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))
from config import (
    MCP_SERVER_FILE,
    REQUIREMENTS_FILE,
    ECR_REPOSITORY_URI,
    RUNTIME_EXECUTION_ROLE,
    AWS_REGION,
    AGENT_NAME,
    PROTOCOL,
    COGNITO_SECRET_NAME,
    validate_config
)


def get_cognito_config(secrets_client):
    """Retrieve Cognito configuration from Secrets Manager"""
    print("Retrieving Cognito configuration...")

    try:
        response = secrets_client.get_secret_value(SecretId=COGNITO_SECRET_NAME)
        config = json.loads(response['SecretString'])
        print(f"  Retrieved configuration from {COGNITO_SECRET_NAME}")
        return config
    except Exception as e:
        print(f"  Failed to retrieve Cognito configuration: {e}")
        sys.exit(1)


def main():
    print("=" * 70)
    print("Step 2: Configure AgentCore Runtime (Navigation Equipment Manuals MCP Server)")
    print("=" * 70)

    # Validate configuration
    try:
        validate_config()
        print("  Configuration validated")
    except ValueError as e:
        print(f"  {e}")
        sys.exit(1)

    secrets_client = boto3.client('secretsmanager', region_name=AWS_REGION)

    # Get Cognito configuration
    cognito_config = get_cognito_config(secrets_client)

    # Verify required files
    print(f"\nVerifying required files...")
    print(f"  MCP Server: {MCP_SERVER_FILE}")
    print(f"  Requirements: {REQUIREMENTS_FILE}")

    # Initialize Runtime
    print(f"\nInitializing AgentCore Runtime...")
    agentcore_runtime = Runtime()

    # Build auth configuration
    auth_config = {
        "customJWTAuthorizer": {
            "allowedClients": [cognito_config['client_id']],
            "discoveryUrl": cognito_config['discovery_url'],
        }
    }

    print(f"\nConfiguring runtime:")
    print(f"  Agent Name: {AGENT_NAME}")
    print(f"  Protocol: {PROTOCOL}")
    print(f"  ECR Repository: {ECR_REPOSITORY_URI}")
    print(f"  Region: {AWS_REGION}")

    try:
        response = agentcore_runtime.configure(
            entrypoint=str(MCP_SERVER_FILE),
            auto_create_execution_role=False,
            execution_role=RUNTIME_EXECUTION_ROLE,
            auto_create_ecr=False,
            ecr_repository=ECR_REPOSITORY_URI,
            requirements_file=str(REQUIREMENTS_FILE),
            region=AWS_REGION,
            authorizer_configuration=auth_config,
            protocol=PROTOCOL,
            agent_name=AGENT_NAME
        )

        print("\nRuntime configuration completed!")
        print("\nGenerated files:")
        print("  - Dockerfile")
        print("  - .dockerignore")
        print("  - .bedrock_agentcore.yaml")

    except Exception as e:
        print(f"\nConfiguration failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    print("\n" + "=" * 70)
    print("Configuration Complete!")
    print("=" * 70)
    print("\nNext step: Run deployment script")


if __name__ == "__main__":
    main()
