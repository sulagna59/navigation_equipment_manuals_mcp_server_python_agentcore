#!/usr/bin/env python3
"""
Step 4: Test Deployed Navigation Equipment Manuals MCP Server
Tests the deployed MCP server by connecting and listing tools
"""
import sys
import json
import asyncio
import boto3
from pathlib import Path
from datetime import timedelta
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))
from config import (
    AWS_REGION,
    COGNITO_SECRET_NAME,
    AGENT_ARN_PARAMETER_NAME
)


def get_credentials():
    """Retrieve Agent ARN and Cognito credentials"""
    ssm_client = boto3.client('ssm', region_name=AWS_REGION)
    secrets_client = boto3.client('secretsmanager', region_name=AWS_REGION)

    print("Retrieving deployment credentials...")

    try:
        # Get Agent ARN
        arn_response = ssm_client.get_parameter(Name=AGENT_ARN_PARAMETER_NAME)
        agent_arn = arn_response['Parameter']['Value']
        print(f"  Agent ARN: {agent_arn}")

        # Get Cognito credentials
        secret_response = secrets_client.get_secret_value(SecretId=COGNITO_SECRET_NAME)
        cognito_config = json.loads(secret_response['SecretString'])
        print(f"  Cognito credentials retrieved")

        return agent_arn, cognito_config

    except Exception as e:
        print(f"  Failed to retrieve credentials: {e}")
        sys.exit(1)


async def test_mcp_server(agent_arn, bearer_token):
    """Test MCP server connection and list tools"""
    # Build MCP URL
    encoded_arn = agent_arn.replace(':', '%3A').replace('/', '%2F')
    mcp_url = f"https://bedrock-agentcore.{AWS_REGION}.amazonaws.com/runtimes/{encoded_arn}/invocations?qualifier=DEFAULT"

    headers = {
        "authorization": f"Bearer {bearer_token}",
        "Content-Type": "application/json"
    }

    print(f"\nConnecting to Navigation Equipment Manuals MCP server...")
    print(f"   URL: {mcp_url}")

    try:
        async with streamablehttp_client(
            mcp_url,
            headers,
            timeout=timedelta(seconds=120),
            terminate_on_close=False
        ) as (read_stream, write_stream, _):
            async with ClientSession(read_stream, write_stream) as session:
                # Initialize session
                await session.initialize()
                print("  Session initialized")

                # List tools
                tool_result = await session.list_tools()

                print(f"\nAvailable Tools ({len(tool_result.tools)}):")
                print("=" * 70)

                for tool in tool_result.tools:
                    print(f"\n  {tool.name}")
                    print(f"   Description: {tool.description}")

                    if hasattr(tool, 'inputSchema') and tool.inputSchema:
                        properties = tool.inputSchema.get('properties', {})
                        if properties:
                            print(f"   Parameters: {list(properties.keys())}")

                print("\n" + "=" * 70)
                print(f"Navigation Equipment Manuals MCP server is operational!")
                print(f"Found {len(tool_result.tools)} tool(s)")

                return True

    except Exception as e:
        print(f"\nConnection failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("=" * 70)
    print("Step 4: Test Deployed Navigation Equipment Manuals MCP Server")
    print("=" * 70)

    # Get credentials
    agent_arn, cognito_config = get_credentials()

    # Run async test
    success = asyncio.run(test_mcp_server(agent_arn, cognito_config['bearer_token']))

    if success:
        print("\n" + "=" * 70)
        print("Deployment Test Passed!")
        print("=" * 70)
        sys.exit(0)
    else:
        print("\n" + "=" * 70)
        print("Deployment Test Failed!")
        print("=" * 70)
        sys.exit(1)


if __name__ == "__main__":
    main()
