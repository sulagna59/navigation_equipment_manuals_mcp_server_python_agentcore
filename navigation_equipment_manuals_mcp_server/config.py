import os
import logging
from dataclasses import dataclass

logger = logging.getLogger("navigation-equipment-manuals-mcp-server")


@dataclass
class Config:
    company_name: str = ""
    # Company / Group Details Database (for IMO-based filtering)
    company_db_uri: str = ""
    company_db_name: str = ""
    # Typesense
    typesense_host: str = ""
    typesense_port: int = 443
    typesense_protocol: str = "https"
    typesense_api_key: str = ""
    # Cohere (optional, for reranking)
    cohere_api_key: str = ""


def load_config() -> Config:
    """Load configuration from environment variables."""
    return Config(
        company_name=os.environ.get("COMPANY_NAME", "Synergy"),
        company_db_uri=os.environ.get("GROUP_DETAILS_MONGO_URI", os.environ.get("COMPANY_DB_URI", "")),
        company_db_name=os.environ.get("GROUP_DETAILS_DB_NAME", os.environ.get("COMPANY_DB_NAME", "")),
        typesense_host=os.environ.get("TYPESENSE_HOST", ""),
        typesense_port=int(os.environ.get("TYPESENSE_PORT", "443")),
        typesense_protocol=os.environ.get("TYPESENSE_PROTOCOL", "https"),
        typesense_api_key=os.environ.get("TYPESENSE_API_KEY", ""),
        cohere_api_key=os.environ.get("COHERE_API_KEY", ""),
    )


# Module-level singleton
config = load_config()
