#!/bin/bash
#
# Complete deployment script for Navigation Equipment Manuals MCP Server to AgentCore
# Runs all deployment steps in sequence
#

set -e  # Exit on error

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=========================================="
echo "Navigation Equipment Manuals MCP Server Deployment to AgentCore"
echo "=========================================="
echo ""

# Check if virtual environment is activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo "Virtual environment not activated"
    echo "Activating .venv..."
    source ../.venv/bin/activate
fi

echo "Step 1: Setup Cognito Authentication"
echo "----------------------------------------"
python 01_setup_cognito.py
echo ""

echo "Step 2: Configure AgentCore Runtime"
echo "----------------------------------------"
python 02_configure_runtime.py
echo ""

echo "Step 3: Deploy to AgentCore"
echo "----------------------------------------"
python 03_deploy.py
echo ""

echo "Step 4: Test Deployment"
echo "----------------------------------------"
python 04_test_deployment.py
echo ""

echo "=========================================="
echo "Deployment Complete!"
echo "=========================================="
echo ""
echo "To cleanup resources, run:"
echo "  python 05_cleanup.py"
