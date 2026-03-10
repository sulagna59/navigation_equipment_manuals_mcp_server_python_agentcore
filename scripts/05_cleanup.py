#!/usr/bin/env python3
"""
Step 5: Cleanup Resources
Removes deployed Navigation Equipment Manuals MCP server and associated resources
"""
import sys
import boto3
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))
from config import (
    AWS_REGION,
    COGNITO_SECRET_NAME,
    AGENT_ARN_PARAMETER_NAME
)


def get_agent_info():
    """Get agent information from Parameter Store"""
    ssm_client = boto3.client('ssm', region_name=AWS_REGION)

    try:
        response = ssm_client.get_parameter(Name=AGENT_ARN_PARAMETER_NAME)
        agent_arn = response['Parameter']['Value']

        # Extract agent ID from ARN
        agent_id = agent_arn.split('/')[-1]

        return agent_arn, agent_id
    except ssm_client.exceptions.ParameterNotFound:
        return None, None
    except Exception as e:
        print(f"  Error getting agent info: {e}")
        return None, None


def main():
    print("=" * 70)
    print("Step 5: Cleanup Navigation Equipment Manuals MCP Server Resources")
    print("=" * 70)

    ssm_client = boto3.client('ssm', region_name=AWS_REGION)
    secrets_client = boto3.client('secretsmanager', region_name=AWS_REGION)
    agentcore_client = boto3.client('bedrock-agentcore-control', region_name=AWS_REGION)

    print("\nThis will delete:")
    print("  - Agent Runtime (stops incurring costs)")
    print("  - Cognito credentials from Secrets Manager")
    print("  - Agent ARN from Parameter Store")
    print("\nNote: ECR repository and Cognito User Pool will NOT be deleted")

    # Get confirmation if running interactively
    if sys.stdout.isatty():
        confirm = input("\nProceed with cleanup? (yes/no): ")
        if confirm.lower() != 'yes':
            print("Cleanup cancelled")
            sys.exit(0)

    print("\nStarting cleanup...")

    # Step 1: Delete Secrets Manager secret
    try:
        secrets_client.delete_secret(
            SecretId=COGNITO_SECRET_NAME,
            ForceDeleteWithoutRecovery=True
        )
        print(f"  Deleted secret: {COGNITO_SECRET_NAME}")
    except secrets_client.exceptions.ResourceNotFoundException:
        print(f"  Secret not found: {COGNITO_SECRET_NAME}")
    except Exception as e:
        print(f"  Failed to delete secret: {e}")

    # Step 2: Get agent info and delete runtime
    agent_arn, agent_id = get_agent_info()

    if agent_id:
        try:
            agentcore_client.delete_agent_runtime(
                agentRuntimeId=agent_id
            )
            print(f"  Deleted agent runtime: {agent_id}")
        except Exception as e:
            print(f"  Failed to delete agent runtime: {e}")
    else:
        print("  Agent runtime not found or already deleted")

    # Step 3: Delete Parameter Store parameter
    try:
        ssm_client.delete_parameter(Name=AGENT_ARN_PARAMETER_NAME)
        print(f"  Deleted parameter: {AGENT_ARN_PARAMETER_NAME}")
    except ssm_client.exceptions.ParameterNotFound:
        print(f"  Parameter not found: {AGENT_ARN_PARAMETER_NAME}")
    except Exception as e:
        print(f"  Failed to delete parameter: {e}")

    print("\n" + "=" * 70)
    print("Cleanup Complete!")
    print("=" * 70)
    print("\nResources preserved:")
    print("  - Cognito User Pool (reusable)")
    print("  - ECR Repository (reusable)")
    print("  - IAM Roles (reusable)")


if __name__ == "__main__":
    main()
