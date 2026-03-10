#!/usr/bin/env python3
"""
Step 1: Setup Cognito Authentication
Creates or retrieves Cognito configuration for Navigation Equipment Manuals MCP server authentication
"""
import sys
import json
import boto3
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))
from config import (
    COGNITO_USER_POOL_ID,
    COGNITO_CLIENT_ID,
    COGNITO_USERNAME,
    COGNITO_PASSWORD,
    COGNITO_SECRET_NAME,
    AWS_REGION,
    get_discovery_url
)


def check_or_create_app_client(cognito_client, pool_id):
    """Check if app client exists or create new one"""
    client_name = 'mcp-server-client'

    print(f"Checking for existing App Client in pool {pool_id}...")

    try:
        # List existing clients
        response = cognito_client.list_user_pool_clients(
            UserPoolId=pool_id,
            MaxResults=60
        )

        for client in response['UserPoolClients']:
            if client['ClientName'] == client_name:
                client_id = client['ClientId']
                print(f"  Found existing App Client: {client_id}")
                return client_id

        # If COGNITO_CLIENT_ID is set in env, use it
        if COGNITO_CLIENT_ID:
            print(f"  Using App Client from environment: {COGNITO_CLIENT_ID}")
            return COGNITO_CLIENT_ID

        print("  No App Client found and COGNITO_CLIENT_ID not set")
        print("Please set COGNITO_CLIENT_ID environment variable or ask admin to create one")
        sys.exit(1)

    except Exception as e:
        print(f"  Error checking App Client: {e}")
        sys.exit(1)


def authenticate_and_get_tokens(cognito_client, client_id, username, password):
    """Authenticate user and get JWT tokens"""
    print(f"Authenticating user: {username}...")

    try:
        response = cognito_client.initiate_auth(
            ClientId=client_id,
            AuthFlow='USER_PASSWORD_AUTH',
            AuthParameters={
                'USERNAME': username,
                'PASSWORD': password
            }
        )

        id_token = response['AuthenticationResult']['IdToken']
        access_token = response['AuthenticationResult']['AccessToken']
        refresh_token = response['AuthenticationResult']['RefreshToken']

        print("  Authentication successful")
        print("  Tokens generated")

        return id_token, access_token, refresh_token

    except Exception as e:
        print(f"  Authentication failed: {e}")
        print("Check username and password")
        sys.exit(1)


def store_cognito_config(secrets_client, config):
    """Store Cognito configuration in AWS Secrets Manager"""
    print(f"Storing configuration in Secrets Manager...")

    try:
        try:
            secrets_client.create_secret(
                Name=COGNITO_SECRET_NAME,
                Description='Cognito credentials for Navigation Equipment Manuals MCP server',
                SecretString=json.dumps(config)
            )
            print(f"  Configuration stored: {COGNITO_SECRET_NAME}")
        except secrets_client.exceptions.ResourceExistsException:
            secrets_client.update_secret(
                SecretId=COGNITO_SECRET_NAME,
                SecretString=json.dumps(config)
            )
            print(f"  Configuration updated: {COGNITO_SECRET_NAME}")

    except Exception as e:
        print(f"  Warning: Failed to store configuration: {e}")
        print("Configuration will need to be passed manually")


def main():
    print("=" * 70)
    print("Step 1: Setup Cognito Authentication (Navigation Equipment Manuals MCP Server)")
    print("=" * 70)

    cognito_client = boto3.client('cognito-idp', region_name=AWS_REGION)
    secrets_client = boto3.client('secretsmanager', region_name=AWS_REGION)

    print(f"\nUsing User Pool: {COGNITO_USER_POOL_ID}")
    print(f"Region: {AWS_REGION}")

    # Get or verify app client
    client_id = check_or_create_app_client(cognito_client, COGNITO_USER_POOL_ID)

    # Authenticate and get tokens
    id_token, access_token, refresh_token = authenticate_and_get_tokens(
        cognito_client,
        client_id,
        COGNITO_USERNAME,
        COGNITO_PASSWORD
    )

    # Build configuration
    config = {
        'user_pool_id': COGNITO_USER_POOL_ID,
        'pool_id': COGNITO_USER_POOL_ID,
        'client_id': client_id,
        'username': COGNITO_USERNAME,
        'password': COGNITO_PASSWORD,
        'id_token': id_token,
        'access_token': access_token,
        'bearer_token': access_token,
        'refresh_token': refresh_token,
        'discovery_url': get_discovery_url()
    }

    # Store configuration
    store_cognito_config(secrets_client, config)

    print("\n" + "=" * 70)
    print("Cognito Setup Complete!")
    print("=" * 70)
    print(f"Pool ID: {config['pool_id']}")
    print(f"Client ID: {config['client_id']}")
    print(f"Username: {config['username']}")
    print(f"Discovery URL: {config['discovery_url']}")
    print("=" * 70)

    # Output for GitHub Actions
    if sys.stdout.isatty():
        print("\nConfiguration stored in Secrets Manager")
    else:
        print(f"::set-output name=client_id::{client_id}")
        print(f"::set-output name=pool_id::{COGNITO_USER_POOL_ID}")


if __name__ == "__main__":
    main()
