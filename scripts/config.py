"""
Configuration management for Navigation Equipment Manuals MCP Server AgentCore deployment
"""
import os
from pathlib import Path

# Project Configuration
PROJECT_ROOT = Path(__file__).parent.parent
MCP_SERVER_FILE = PROJECT_ROOT / "navigation_equipment_manuals_mcp_server" / "server.py"
REQUIREMENTS_FILE = PROJECT_ROOT / "requirements.txt"

# AWS Configuration
AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")
AWS_ACCOUNT_ID = os.getenv("AWS_ACCOUNT_ID", "205662215339")

# Cognito Configuration (Hardcoded - from existing pool)
COGNITO_USER_POOL_ID = os.getenv("COGNITO_USER_POOL_ID", "ap-south-1_E3jcvQAsW")
COGNITO_CLIENT_ID = os.getenv("COGNITO_CLIENT_ID", "")  # Set via environment
COGNITO_USERNAME = os.getenv("COGNITO_USERNAME", "testuser@example.com")
COGNITO_PASSWORD = os.getenv("COGNITO_PASSWORD", "McpTestUser123!")

# ECR Configuration (Existing repository)
ECR_REPOSITORY_NAME = "agent/siya-agentcore"
ECR_REPOSITORY_URI = f"{AWS_ACCOUNT_ID}.dkr.ecr.{AWS_REGION}.amazonaws.com/{ECR_REPOSITORY_NAME}"

# IAM Roles (Existing roles)
RUNTIME_EXECUTION_ROLE = os.getenv(
    "RUNTIME_EXECUTION_ROLE",
    "arn:aws:iam::205662215339:role/AmazonBedrockAgentCoreSDKRuntime-ap-south-1-645a687eb7"
)
CODEBUILD_ROLE = os.getenv(
    "CODEBUILD_ROLE",
    "arn:aws:iam::205662215339:role/AmazonBedrockAgentCoreSDKCodeBuild-ap-south-1-7f3ae149b4"
)

# AgentCore Configuration
AGENT_NAME = "navigation_equipment_manuals_mcp_server_agentcore"
PROTOCOL = "MCP"

# AWS Secrets/Parameters
COGNITO_SECRET_NAME = "navigation_equipment_manuals_mcp_server/cognito/credentials"
AGENT_ARN_PARAMETER_NAME = "/navigation_equipment_manuals_mcp_server/runtime/agent_arn"

def validate_config():
    """Validate that required configuration is present"""
    errors = []
    if not MCP_SERVER_FILE.exists():
        errors.append(f"MCP server file not found: {MCP_SERVER_FILE}")
    if not REQUIREMENTS_FILE.exists():
        errors.append(f"Requirements file not found: {REQUIREMENTS_FILE}")
    if not COGNITO_CLIENT_ID:
        errors.append("COGNITO_CLIENT_ID environment variable not set")
    if errors:
        raise ValueError("Configuration errors:\n" + "\n".join(f"  - {e}" for e in errors))
    return True

def get_discovery_url():
    """Get Cognito discovery URL"""
    return f"https://cognito-idp.{AWS_REGION}.amazonaws.com/{COGNITO_USER_POOL_ID}/.well-known/openid-configuration"

if __name__ == "__main__":
    print("Configuration:")
    print(f"  AWS Region: {AWS_REGION}")
    print(f"  AWS Account: {AWS_ACCOUNT_ID}")
    print(f"  Cognito Pool: {COGNITO_USER_POOL_ID}")
    print(f"  ECR Repository: {ECR_REPOSITORY_URI}")
    print(f"  Agent Name: {AGENT_NAME}")
    try:
        validate_config()
        print("\n  Configuration valid!")
    except ValueError as e:
        print(f"\n  {e}")
