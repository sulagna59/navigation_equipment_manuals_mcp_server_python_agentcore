FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim
WORKDIR /app

# Configure UV for container environment
ENV UV_SYSTEM_PYTHON=1 UV_COMPILE_BYTECODE=1

COPY requirements.txt requirements.txt
# Install from requirements file
RUN uv pip install -r requirements.txt

RUN uv pip install aws-opentelemetry-distro>=0.10.1

# Set AWS region environment variable
ENV AWS_REGION=ap-south-1
ENV AWS_DEFAULT_REGION=ap-south-1

# Signal that this is running in Docker for host binding logic
ENV DOCKER_CONTAINER=1

# Create non-root user
RUN useradd -m -u 1000 bedrock_agentcore
USER bedrock_agentcore

EXPOSE 8080
EXPOSE 8000

# Copy the Navigation Equipment Manuals MCP server package
COPY navigation_equipment_manuals_mcp_server/ navigation_equipment_manuals_mcp_server/

CMD ["opentelemetry-instrument", "python", "-m", "navigation_equipment_manuals_mcp_server"]
