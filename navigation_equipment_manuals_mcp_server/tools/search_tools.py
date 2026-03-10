"""Search tools — smart manual search and vector content search."""

import json
import logging
from typing import Any, Optional

from ..db import typesense_search
from ..company_filtering import company_filter
from ..helpers import sanitize_filter_value, format_hit, cohere_rerank, get_list_of_artifacts

logger = logging.getLogger("navigation-equipment-manuals-mcp-server")

COLLECTION = "navigation_manuals"


async def smart_navigation_manual_search(
    query: str = "",
    search_type: str = "",
    filters: Optional[dict[str, Any]] = None,
    max_results: int = 7,
) -> str:
    """Universal search for navigation equipment manuals with Cohere reranking."""
    filters = filters or {}
    if not search_type:
        search_type = "hybrid" if query else "browse"

    # Build filter string from filters dict
    filter_parts: list[str] = []
    for field, value in filters.items():
        if value:
            if field == "page_range" and isinstance(value, list) and len(value) == 2:
                filter_parts.append(f"pageNumber:>={value[0]} && pageNumber:<={value[1]}")
            else:
                filter_parts.append(f"{field}:{sanitize_filter_value(str(value))}")

    initial_filter = " && ".join(filter_parts) if filter_parts else ""

    # Apply company IMO restrictions
    filter_string = await company_filter.update_typesense_filter_with_company_imos(initial_filter)

    # Build search query
    if search_type == "browse":
        search_query: dict[str, Any] = {
            "q": "*",
            "query_by": "embText",
            "prefix": False,
            "per_page": max_results,
            "include_fields": "documentHeader,documentName,chapter,section,revNo,originalText,documentLink",
        }
    else:
        search_query = {
            "q": query,
            "query_by": "embedding",
            "prefix": False,
            "per_page": max_results,
            "include_fields": "documentHeader,documentName,chapter,section,revNo,originalText,documentLink",
        }

    if filter_string:
        search_query["filter_by"] = filter_string

    try:
        result = await typesense_search(COLLECTION, search_query)
    except Exception as e:
        return json.dumps({"error": f"Error during navigation manual search: {e}"})

    hits = result.get("hits", [])

    # Apply Cohere reranking if we have hits and a query
    if hits and query:
        docs_with_originals = []
        for i, hit in enumerate(hits[:50]):
            doc = hit.get("document", {})
            text = doc.get("originalText", "")
            if text:
                docs_with_originals.append({"text": text, "original": doc, "hit_index": i})

        if docs_with_originals:
            texts = [d["text"] for d in docs_with_originals]
            rerank_result = await cohere_rerank(query, texts, top_n=min(5, len(texts)))
            if rerank_result is not None:
                top_results = [docs_with_originals[r["index"]]["original"] for r in rerank_result]

                link_data = [
                    {"title": doc.get("documentName", "Unknown Document"), "url": doc["documentLink"]}
                    for doc in top_results
                    if doc.get("documentLink")
                ]
                artifact_data = get_list_of_artifacts("smart_navigation_manual_search", link_data)

                content = {"type": "text", "text": json.dumps(top_results, indent=2)}
                return json.dumps({"content": [content, *artifact_data]})

    # Format results (no reranking fallback)
    formatted_results = {
        "search_metadata": {
            "query": query,
            "search_type": search_type,
            "filters_applied": filters,
            "total_found": result.get("found", 0),
            "returned": min(result.get("found", 0), max_results),
        },
        "results": [format_hit(hit, hit.get("document", {})) for hit in hits],
    }

    link_data = [
        {"title": hit.get("document", {}).get("documentName", "Unknown Document"), "url": hit["document"]["documentLink"]}
        for hit in hits
        if hit.get("document", {}).get("documentLink")
    ]
    artifact_data = get_list_of_artifacts("smart_navigation_manual_search", link_data)

    content = {"type": "text", "text": json.dumps(formatted_results, indent=2)}
    return json.dumps({"content": [content, *artifact_data]})


async def search_manual_content(
    maker: str = "",
    model: str = "",
    equipment: str = "",
    manual_type: str = "",
    user_query: str = "",
) -> str:
    """Search manual content with optional filters and Cohere reranking."""
    filter_parts: list[str] = []

    if maker and maker.strip():
        filter_parts.append(f"maker:={maker}")
    if model and model.strip():
        filter_parts.append(f"model:={model}")
    if equipment and equipment.strip():
        filter_parts.append(f"equipment:={equipment}")
    if manual_type and manual_type.strip():
        if manual_type == "installation":
            filter_parts.append("documentType:=Installation Manual")
        elif manual_type == "operation":
            filter_parts.append("documentType:=[Operation Manual, Instruction Manual]")
        elif manual_type == "service":
            filter_parts.append("documentType:=Service Manual")
        else:
            return json.dumps({"error": f"Invalid manual type: {manual_type}"})

    initial_filter = " && ".join(filter_parts) if filter_parts else ""
    filter_string = await company_filter.update_typesense_filter_with_company_imos(initial_filter)

    search_query: dict[str, Any] = {
        "q": user_query or "*",
        "query_by": "embedding,embText",
        "per_page": 10,
        "include_fields": "documentName,documentType,documentLink,equipment,maker,model,originalText",
        "prefix": False,
    }
    if filter_string:
        search_query["filter_by"] = filter_string

    try:
        result = await typesense_search(COLLECTION, search_query)
    except Exception as e:
        return json.dumps({"error": f"Error searching manual content: {e}"})

    hits = result.get("hits", [])

    # Apply Cohere reranking if we have hits and a query
    if hits and user_query:
        docs_with_originals = []
        for hit in hits:
            doc = hit.get("document", {})
            if doc.get("originalText"):
                docs_with_originals.append({"text": doc["originalText"], "original": doc})

        if docs_with_originals:
            texts = [d["text"] for d in docs_with_originals]
            rerank_result = await cohere_rerank(user_query, texts, top_n=5)
            if rerank_result is not None:
                top_results = [docs_with_originals[r["index"]]["original"] for r in rerank_result]

                link_data = [
                    {"title": doc.get("documentName", "Unknown Document"), "url": doc["documentLink"]}
                    for doc in top_results
                    if doc.get("documentLink")
                ]
                artifact_data = get_list_of_artifacts("search_manual_content", link_data)

                content = {"type": "text", "text": json.dumps(top_results, indent=2)}
                return json.dumps({"content": [content, *artifact_data]})

    # Fallback: return original results
    docs = [hit.get("document", {}) for hit in hits]
    link_data = [
        {"title": doc.get("documentName", "Unknown Document"), "url": doc["documentLink"]}
        for doc in docs
        if doc.get("documentLink")
    ]
    artifact_data = get_list_of_artifacts("search_manual_content", link_data)

    content = {"type": "text", "text": json.dumps(docs, indent=2)}
    return json.dumps({"content": [content, *artifact_data]})
