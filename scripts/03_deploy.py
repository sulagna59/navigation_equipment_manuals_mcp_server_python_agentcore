#!/usr/bin/env python3
"""
Step 3: Deploy Navigation Equipment Manuals MCP Server to AgentCore Runtime
Deploys or updates the Navigation Equipment Manuals MCP server on AWS Bedrock AgentCore
"""
import sys
import yaml
import boto3
from pathlib import Path
from bedrock_agentcore_starter_toolkit.notebook import Runtime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))
from config import (
    AWS_REGION,
    AGENT_NAME,
    AGENT_ARN_PARAMETER_NAME
)


def check_existing_runtime():
    """Check if MCP server runtime already exists in .bedrock_agentcore.yaml"""
    config_path = Path(__file__).parent.parent / '.bedrock_agentcore.yaml'

    if not config_path.exists():
        return None, None

    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)

        if config and 'agents' in config and AGENT_NAME in config['agents']:
            runtime_config = config['agents'][AGENT_NAME]
            bedrock_config = runtime_config.get('bedrock_agentcore', {})
            runtime_arn = bedrock_config.get('agent_arn')
            runtime_id = bedrock_config.get('agent_id')

            if runtime_arn and runtime_id:
                return runtime_arn, runtime_id
    except Exception as e:
        print(f"  Warning: Could not read existing config: {e}")

    return None, None


def store_runtime_arn(ssm_client, runtime_arn):
    """Store Runtime ARN in Parameter Store"""
    print(f"\nStoring Runtime ARN in Parameter Store...")

    try:
        ssm_client.put_parameter(
            Name=AGENT_ARN_PARAMETER_NAME,
            Value=runtime_arn,
            Type='String',
            Description='AgentCore Runtime ARN for Navigation Equipment Manuals MCP server',
            Overwrite=True
        )
        print(f"  Runtime ARN stored: {AGENT_ARN_PARAMETER_NAME}")
    except Exception as e:
        print(f"  Warning: Failed to store Runtime ARN: {e}")


def main():
    print("=" * 70)
    print("Step 3: Deploy Navigation Equipment Manuals MCP Server to AgentCore Runtime")
    print("=" * 70)

    ssm_client = boto3.client('ssm', region_name=AWS_REGION)

    # Check if MCP server runtime already exists
    existing_runtime_arn, existing_runtime_id = check_existing_runtime()

    if existing_runtime_arn:
        print(f"\n  Existing Navigation Equipment Manuals MCP server runtime detected:")
        print(f"  Runtime ID: {existing_runtime_id}")
        print(f"  Runtime ARN: {existing_runtime_arn}")
        print(f"\n  Updating existing MCP server: {AGENT_NAME}")
        deployment_type = "UPDATE"
    else:
        print(f"\n  No existing runtime found")
        print(f"\n  Deploying new MCP server: {AGENT_NAME}")
        deployment_type = "CREATE"

    # Initialize Runtime (configuration should already exist)
    print(f"\nInitializing AgentCore Runtime...")
    agentcore_runtime = Runtime()

    print("  This may take 5-10 minutes...")
    print("\nSteps:")
    print("  1. Building Docker image in CodeBuild")
    print("  2. Pushing image to ECR")

    if deployment_type == "UPDATE":
        print("  3. Updating AgentCore Runtime")
        print("  4. Redeploying MCP server")
    else:
        print("  3. Creating AgentCore Runtime")
        print("  4. Deploying MCP server")
    print()

    try:
        launch_result = agentcore_runtime.launch()

        print("\n" + "=" * 70)
        if deployment_type == "UPDATE":
            print("Navigation Equipment Manuals MCP Server Update Complete!")
        else:
            print("Navigation Equipment Manuals MCP Server Deployment Complete!")
        print("=" * 70)
        print(f"\nRuntime ARN: {launch_result.agent_arn}")
        print(f"Runtime ID: {launch_result.agent_id}")

        if hasattr(launch_result, 'ecr_uri'):
            print(f"ECR URI: {launch_result.ecr_uri}")

        # Store Runtime ARN
        store_runtime_arn(ssm_client, launch_result.agent_arn)

        # Output for GitHub Actions
        if not sys.stdout.isatty():
            print(f"::set-output name=agent_arn::{launch_result.agent_arn}")
            print(f"::set-output name=agent_id::{launch_result.agent_id}")

        print("\n" + "=" * 70)
        print("Next step: Test the deployment")
        print("=" * 70)

    except Exception as e:
        print(f"\nDeployment failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
