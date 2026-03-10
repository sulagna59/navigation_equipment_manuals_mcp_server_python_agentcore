"""Listing tools — manufacturers, equipment types, models, and manuals."""

import json
import logging
from typing import Any

from ..db import typesense_search
from ..company_filtering import company_filter
from ..helpers import get_list_of_artifacts

logger = logging.getLogger("navigation-equipment-manuals-mcp-server")

COLLECTION = "navigation_manuals"


async def list_equipment_manufacturers() -> str:
    """List all unique navigation equipment manufacturers using faceting."""
    try:
        result = await typesense_search(COLLECTION, {
            "q": "*",
            "query_by": "maker",
            "facet_by": "maker",
            "max_facet_values": 1000,
            "per_page": 0,
        })

        makers: list[str] = []
        for facet in result.get("facet_counts", []):
            if facet.get("field_name") == "maker":
                makers = sorted(
                    count["value"]
                    for count in facet.get("counts", [])
                    if count.get("value", "").strip()
                )
                break

        return json.dumps(makers, indent=2)

    except Exception as e:
        return json.dumps({"error": f"Error retrieving manufacturers list: {e}"})


async def list_navigation_equipment_types(maker: str = "") -> str:
    """List all unique equipment types, optionally filtered by maker."""
    try:
        filter_parts: list[str] = []
        if maker and maker.strip():
            filter_parts.append(f"maker:={maker}")

        initial_filter = " && ".join(filter_parts) if filter_parts else ""
        filter_string = await company_filter.update_typesense_filter_with_company_imos(initial_filter)

        search_query: dict[str, Any] = {
            "q": "*",
            "query_by": "equipment",
            "facet_by": "equipment",
            "max_facet_values": 1000,
            "per_page": 0,
        }
        if filter_string:
            search_query["filter_by"] = filter_string

        result = await typesense_search(COLLECTION, search_query)

        equipment_types: list[str] = []
        for facet in result.get("facet_counts", []):
            if facet.get("field_name") == "equipment":
                equipment_types = sorted(
                    count["value"]
                    for count in facet.get("counts", [])
                    if count.get("value", "").strip()
                )
                break

        return json.dumps(equipment_types, indent=2)

    except Exception as e:
        return json.dumps({"error": f"Error retrieving equipment types list: {e}"})


async def list_navigation_equipment_models(maker: str = "", equipment: str = "") -> str:
    """List equipment models, optionally filtered by maker or equipment type."""
    try:
        filter_parts: list[str] = []
        if maker and maker.strip():
            filter_parts.append(f"maker:={maker}")
        if equipment and equipment.strip():
            filter_parts.append(f"equipment:={equipment}")

        initial_filter = " && ".join(filter_parts) if filter_parts else ""
        filter_string = await company_filter.update_typesense_filter_with_company_imos(initial_filter)

        search_query: dict[str, Any] = {
            "q": "*",
            "query_by": "model",
            "group_by": "model",
            "per_page": 100,
            "include_fields": "model,maker,equipment,documentType",
        }
        if filter_string:
            search_query["filter_by"] = filter_string

        result = await typesense_search(COLLECTION, search_query)

        total_found = result.get("found", 0)
        grouped_hits = result.get("grouped_hits", [])

        model_data: list[dict[str, Any]] = []
        for group in grouped_hits:
            model_name = group.get("group_key", [None])[0]
            hits = group.get("hits", [])
            if hits and hits[0].get("document"):
                doc = hits[0]["document"]
                entry: dict[str, Any] = {"model": model_name}
                if not maker:
                    entry["maker"] = doc.get("maker", "")
                if not equipment:
                    entry["equipment"] = doc.get("equipment", "")
                entry["available_manuals"] = doc.get("documentType", "")
                model_data.append(entry)

        response_data = {
            "models": model_data,
            "metadata": {
                "total_unique_models": len(model_data),
                "total_documents_found": total_found,
                "filters_applied": filter_parts if filter_parts else "none",
                "pagination_warning": (
                    "Results may be truncated. Consider using filters to narrow the search."
                    if len(grouped_hits) >= 100 else None
                ),
            },
        }

        return json.dumps(response_data, indent=2)

    except Exception as e:
        return json.dumps({"error": f"Error retrieving equipment models list: {e}"})


async def find_equipment_manuals(
    maker: str = "",
    model: str = "",
    equipment: str = "",
) -> str:
    """Find all available manuals for specified equipment. Requires at least one filter."""
    filter_parts: list[str] = []
    if maker:
        filter_parts.append(f"maker:{maker}")
    if model:
        filter_parts.append(f"model:{model}")
    if equipment:
        filter_parts.append(f"equipment:{equipment}")

    if not filter_parts:
        return json.dumps({
            "error": "At least one filter (maker, model, or equipment) must be provided to avoid fetching all documents",
            "suggestion": "Please specify at least one of: maker, model, or equipment type",
            "available_actions": "try using other tools to get the maker / model / equipment type",
            "parameters_received": {
                "maker": maker,
                "model": model,
                "equipment": equipment,
            },
        }, indent=2)

    initial_filter = " && ".join(filter_parts)
    filter_string = await company_filter.update_typesense_filter_with_company_imos(initial_filter)

    try:
        result = await typesense_search(COLLECTION, {
            "q": "*",
            "group_by": "documentName",
            "per_page": 100,
            "include_fields": "documentName,documentType,documentLink,maker,model,equipment",
            "filter_by": filter_string,
        })
    except Exception as e:
        return json.dumps({"error": f"Error retrieving equipment manuals: {e}"})

    grouped_hits = result.get("grouped_hits", [])

    manuals = []
    for group in grouped_hits:
        doc = group.get("hits", [{}])[0].get("document", {})
        manuals.append({
            "documentName": group.get("group_key", [None])[0],
            "documentType": doc.get("documentType", ""),
            "documentLink": doc.get("documentLink", ""),
            "maker": doc.get("maker", ""),
            "model": doc.get("model", ""),
            "equipment": doc.get("equipment", ""),
        })

    link_data = [
        {"title": m.get("documentName", "Unknown Document"), "url": m["documentLink"]}
        for m in manuals
        if m.get("documentLink")
    ]
    artifact_data = get_list_of_artifacts("find_equipment_manuals", link_data)

    content = {"type": "text", "text": json.dumps(manuals, indent=2)}
    return json.dumps({"content": [content, *artifact_data]})
