# Navigation Equipment Manuals MCP Server (Python / AgentCore)

Python port of the TypeScript `navigation_equipment_manuals_mcp_server` for deployment on AWS Bedrock AgentCore.

## Tools (6)

| Tool | Description |
|------|-------------|
| `smart_navigation_manual_search` | Universal search/browse for navigation equipment manuals with Cohere reranking |
| `search_manual_content` | Search manual content by natural language query with optional filters |
| `list_equipment_manufacturers` | List all unique navigation equipment manufacturers |
| `list_navigation_equipment_types` | List all equipment types, optionally filtered by manufacturer |
| `list_navigation_equipment_models` | List equipment models, filtered by manufacturer or equipment type |
| `find_equipment_manuals` | Find all available manuals for specified equipment (requires at least one filter) |

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `TYPESENSE_HOST` | Yes | — | Typesense server host |
| `TYPESENSE_PORT` | No | `443` | Typesense server port |
| `TYPESENSE_PROTOCOL` | No | `https` | Typesense protocol |
| `TYPESENSE_API_KEY` | Yes | — | Typesense API key |
| `COHERE_API_KEY` | No | — | Cohere API key for reranking (optional) |
| `COMPANY_NAME` | No | `Synergy` | Company name for IMO-based filtering |
| `GROUP_DETAILS_MONGO_URI` | No | — | MongoDB URI for company IMO lookups |
| `GROUP_DETAILS_DB_NAME` | No | — | MongoDB database name for company IMO lookups |

## Local Development

```bash
cd navigation_equipment_manuals_mcp_server_python_agentcore
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m navigation_equipment_manuals_mcp_server
```

## Deployment

### Quick Deploy (AgentCore CLI)
```bash
./scripts/deploy_agentcore.sh
```

### Full Deploy (with Cognito setup)
```bash
./scripts/deploy_all.sh
```

### Step-by-Step
```bash
cd scripts
python 01_setup_cognito.py
python 02_configure_runtime.py
python 03_deploy.py
python 04_test_deployment.py
```
