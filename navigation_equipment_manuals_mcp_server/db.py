import asyncio
import logging
from typing import Any

import typesense
from motor.motor_asyncio import AsyncIOMotorClient

from .config import config

logger = logging.getLogger("navigation-equipment-manuals-mcp-server")

# ---------------------------------------------------------------------------
# MongoDB (async via motor)
# ---------------------------------------------------------------------------
_mongo_clients: dict[str, AsyncIOMotorClient] = {}


async def get_db(mongo_uri: str, db_name: str):
    """Get an async MongoDB database handle with connection pooling."""
    if mongo_uri not in _mongo_clients:
        _mongo_clients[mongo_uri] = AsyncIOMotorClient(
            mongo_uri,
            maxPoolSize=10,
            minPoolSize=2,
            serverSelectionTimeoutMS=30000,
            socketTimeoutMS=45000,
        )
    return _mongo_clients[mongo_uri][db_name]


# ---------------------------------------------------------------------------
# Typesense (sync client, wrapped for async)
# ---------------------------------------------------------------------------
_typesense_client: typesense.Client | None = None


def get_typesense_client() -> typesense.Client:
    """Get or create the Typesense client singleton."""
    global _typesense_client
    if _typesense_client is None:
        _typesense_client = typesense.Client({
            "nodes": [{
                "host": config.typesense_host,
                "port": str(config.typesense_port),
                "protocol": config.typesense_protocol,
            }],
            "api_key": config.typesense_api_key,
            "connection_timeout_seconds": 10,
        })
    return _typesense_client


async def typesense_search(collection: str, params: dict[str, Any]) -> dict[str, Any]:
    """Async wrapper around synchronous Typesense search."""
    client = get_typesense_client()
    return await asyncio.to_thread(
        client.collections[collection].documents.search, params
    )
