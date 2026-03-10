#!/bin/bash
#
# Deploy Navigation Equipment Manuals MCP Server to AgentCore using AgentCore CLI
#

set -e  # Exit on error

AGENT_NAME="${AGENT_NAME:-navigation_equipment_manuals_mcp_server_agentcore}"
AWS_REGION="${AWS_REGION:-ap-south-1}"

# Get script directory and change to project root
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
cd "${PROJECT_ROOT}"

echo "============================================"
echo "  Navigation Equipment Manuals MCP Server AgentCore Deployment"
echo "  Agent: ${AGENT_NAME}"
echo "  Region: ${AWS_REGION}"
echo "  Working Directory: ${PROJECT_ROOT}"
echo "============================================"

# Check if agentcore CLI is installed
if ! command -v agentcore &> /dev/null; then
    echo "agentcore CLI not found"
    echo "Installing..."
    pip install bedrock-agentcore bedrock-agentcore-starter-toolkit
fi

echo ""
echo "Step 1: Launching AgentCore..."
echo "----------------------------------------"

# Launch with Navigation Equipment Manuals-specific environment variables
agentcore launch -a "${AGENT_NAME}" \
    --env TRANSPORT_MODE=http \
    --env NODE_ENV=production \
    --env GROUP_DETAILS_MONGO_URI="${GROUP_DETAILS_MONGO_URI}" \
    --env GROUP_DETAILS_DB_NAME="${GROUP_DETAILS_DB_NAME}" \
    --env TYPESENSE_HOST="${TYPESENSE_HOST}" \
    --env TYPESENSE_PORT="${TYPESENSE_PORT}" \
    --env TYPESENSE_PROTOCOL="${TYPESENSE_PROTOCOL}" \
    --env TYPESENSE_API_KEY="${TYPESENSE_API_KEY}" \
    --env COHERE_API_KEY="${COHERE_API_KEY}" \
    --env COMPANY_NAME="${COMPANY_NAME}" \
    --auto-update-on-conflict

echo ""
echo "Step 2: Deploying to AgentCore..."
echo "----------------------------------------"

agentcore deploy --auto-update-on-conflict

echo ""
echo "============================================"
echo "Deployment Complete!"
echo "============================================"

# Get Agent ARN from config
if [ -f ".bedrock_agentcore.yaml" ]; then
    RUNTIME_ARN=$(grep 'agent_arn' .bedrock_agentcore.yaml | head -1 | awk '{print $2}')
    echo ""
    echo "Agent ARN: ${RUNTIME_ARN}"

    # Store in SSM Parameter Store
    if [ -n "${RUNTIME_ARN}" ]; then
        aws ssm put-parameter \
            --name "/navigation_equipment_manuals_mcp_server/runtime/agent_arn" \
            --value "${RUNTIME_ARN}" \
            --type String \
            --description "Agent ARN for Navigation Equipment Manuals MCP server" \
            --overwrite \
            --region "${AWS_REGION}" 2>/dev/null || true
        echo "Agent ARN stored in Parameter Store"
    fi
fi

echo ""
echo "Next: Test the deployment with 04_test_deployment.py"
