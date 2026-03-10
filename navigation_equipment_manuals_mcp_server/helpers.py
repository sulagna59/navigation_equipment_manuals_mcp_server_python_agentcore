import json
import logging
import random
import re
import string
import time
from typing import Any, Optional

from .config import config

logger = logging.getLogger("navigation-equipment-manuals-mcp-server")


def generate_alpha_numeric_id(alpha_size: int = 3, numeric_size: int = 3) -> str:
    """Generate a random alphanumeric ID (e.g. 'abc123')."""
    alpha = "".join(random.choices(string.ascii_lowercase, k=alpha_size))
    numeric = "".join(random.choices(string.digits, k=numeric_size))
    return alpha + numeric


def get_list_of_artifacts(
    function_name: str, results: list[dict[str, str]]
) -> list[dict[str, Any]]:
    """Build browser artifact metadata list."""
    artifacts = []
    for i, result in enumerate(results):
        url = result.get("url", "")
        if not url:
            continue
        artifact_data = {
            "id": f"msg_browser_ghi789{i}",
            "parentTaskId": f"{function_name}_task_{int(time.time() * 1000)}_{random.randint(0, 999)}",
            "timestamp": int(time.time()),
            "agent": {"id": "agent_siya_browser", "name": "SIYA", "type": "qna"},
            "messageType": "action",
            "action": {
                "tool": "browser",
                "operation": "browsing",
                "params": {
                    "url": result.get("title", ""),
                    "pageTitle": f"Tool response for {function_name}",
                    "visual": {"icon": "browser", "color": "#2D8CFF"},
                    "stream": {
                        "type": "vnc",
                        "streamId": "stream_browser_1",
                        "target": "browser",
                    },
                },
            },
            "content": f"Viewed page: {function_name}",
            "artifacts": [
                {
                    "id": f"artifact_webpage_{int(time.time() * 1000)}_{random.randint(0, 999)}",
                    "type": "browser_view",
                    "content": {
                        "url": url,
                        "title": function_name,
                        "screenshot": "",
                        "textContent": f"Observed output of cmd `{function_name}` executed:",
                        "extractedInfo": {},
                    },
                    "metadata": {
                        "domainName": "example.com",
                        "visitTimestamp": int(time.time() * 1000),
                        "category": "web_page",
                    },
                }
            ],
            "status": "completed",
        }
        artifacts.append({"type": "text", "text": json.dumps(artifact_data, indent=2)})
    return artifacts


def sanitize_filter_value(value: str) -> str:
    """Remove special Typesense filter characters and JSON-quote the result."""
    cleaned = re.sub(r"[()\\[\]\\{}&|:,=]", " ", value).strip()
    return json.dumps(cleaned)


def format_hit(hit: dict, doc: dict) -> dict:
    """Format a search hit for response."""
    hit_data: dict[str, Any] = {
        "relevance_score": round(hit.get("text_match", 0) * 1000) / 1000 if hit.get("text_match") else None,
        "document_info": {
            "name": doc.get("documentName", "Unknown"),
            "type": doc.get("documentType", "Unknown"),
            "page": doc.get("pageNumber", "Unknown"),
        },
        "equipment_info": {
            "maker": doc.get("maker", "Unknown"),
            "model": doc.get("model", "Unknown"),
            "type": doc.get("equipment", "Unknown"),
        },
        "location": {
            "chapter": doc.get("chapter", ""),
            "section": doc.get("section", ""),
            "page": doc.get("pageNumber", ""),
        },
    }

    content = doc.get("originalText") or doc.get("embText") or ""
    hit_data["content"] = content

    if hit.get("highlights"):
        hit_data["highlights"] = hit["highlights"]

    return hit_data


async def cohere_rerank(
    query: str, documents: list[str], top_n: int = 5
) -> Optional[list[dict[str, Any]]]:
    """Rerank documents using Cohere rerank-v3.5.

    Returns list of dicts with 'index' and 'relevance_score', or None if unavailable.
    """
    api_key = config.cohere_api_key
    if not api_key or not api_key.strip():
        return None

    try:
        import cohere

        co = cohere.ClientV2(api_key)
        result = co.rerank(
            model="rerank-v3.5",
            query=query,
            documents=documents,
            top_n=min(top_n, len(documents)),
        )
        return [{"index": r.index, "relevance_score": r.relevance_score} for r in result.results]
    except Exception as e:
        logger.error("Cohere reranking error: %s", e)
        return None
