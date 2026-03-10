"""
Navigation Equipment Manuals MCP Server (Python / FastMCP)

Search and browse navigation equipment manuals for manufacturers
like FURUNO, JRC, SIMRAD, etc. Includes smart search, listing,
and content search with Cohere reranking.
"""

import logging
from typing import Any, Optional

from mcp.server.fastmcp import FastMCP

from .config import config

# ---------------------------------------------------------------------------
# Logging (stderr so stdout stays clean for JSON-RPC)
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("navigation-equipment-manuals-mcp-server")

# ---------------------------------------------------------------------------
# FastMCP server
# ---------------------------------------------------------------------------
mcp = FastMCP("navigation-equipment-manuals", host="0.0.0.0", stateless_http=True)


# ============================================================================
# SEARCH TOOLS (2)
# ============================================================================

@mcp.tool()
async def smart_navigation_manual_search(
    query: str = "",
    search_type: str = "",
    filters: Optional[dict[str, Any]] = None,
    max_results: int = 7,
) -> str:
    """Search or browse navigation equipment manuals.

    Returns relevant manual sections with content and download links.

    Parameters:
        query: Natural language search query. Leave empty for browsing mode.
               Examples: 'radar calibration procedure', 'AIS not showing targets',
               'power consumption specifications'
        search_type: Search strategy: 'browse' for listing documents, 'hybrid' for
                     intelligent content matching.
        filters: Optional filters to narrow results. Supports: maker, model, equipment,
                 documentName, documentType, chapter, section, page_range ([start, end]).
        max_results: Maximum number of results to return (1-10, default 7).
    """
    from .tools.search_tools import smart_navigation_manual_search as _fn
    return await _fn(query, search_type, filters, max_results)


@mcp.tool()
async def search_manual_content(
    maker: str = "",
    model: str = "",
    equipment: str = "",
    manual_type: str = "",
    user_query: str = "",
) -> str:
    """Search manual content using a natural language query.

    Optionally filter by manufacturer, model, equipment type, or manual type.
    Returns relevant manual sections with content and links.

    Parameters:
        maker: Optional. The specific manufacturer. Examples: 'Simrad', 'JMA'.
        model: Optional. The specific model name or number. Examples: 'GP-90', 'FMD-3200'.
        equipment: Optional. The specific equipment type. Examples: 'GPS', 'Radar', 'Autopilot'.
        manual_type: Optional. Type of manual: installation, operation, or service.
        user_query: Optional. Natural language query to search manual content.
    """
    from .tools.search_tools import search_manual_content as _fn
    return await _fn(maker, model, equipment, manual_type, user_query)


# ============================================================================
# LISTING TOOLS (4)
# ============================================================================

@mcp.tool()
async def list_equipment_manufacturers() -> str:
    """Returns a complete list of all navigation equipment manufacturers.

    Use this to check available manufacturers and their exact names.
    """
    from .tools.listing_tools import list_equipment_manufacturers as _fn
    return await _fn()


@mcp.tool()
async def list_navigation_equipment_types(maker: str = "") -> str:
    """Returns all available equipment types (e.g., RADAR, ECDIS, GPS, Autopilot).

    Optionally filter by manufacturer. Use this to verify equipment type
    availability and exact names.

    Parameters:
        maker: Optional. The specific manufacturer to filter by.
    """
    from .tools.listing_tools import list_navigation_equipment_types as _fn
    return await _fn(maker)


@mcp.tool()
async def list_navigation_equipment_models(maker: str = "", equipment: str = "") -> str:
    """Returns available equipment models, optionally filtered by manufacturer or equipment type.

    Includes model names with associated manufacturer and equipment type information.

    Parameters:
        maker: Optional. The specific manufacturer to filter by.
        equipment: Optional. The specific equipment type to filter by.
    """
    from .tools.listing_tools import list_navigation_equipment_models as _fn
    return await _fn(maker, equipment)


@mcp.tool()
async def find_equipment_manuals(
    maker: str = "",
    model: str = "",
    equipment: str = "",
) -> str:
    """Returns all available manuals for specified equipment.

    Requires at least one filter (manufacturer, model, or equipment type).
    Includes manual names, types, and download links.

    Parameters:
        maker: The specific manufacturer to filter by.
        model: The specific model name or number to filter by.
        equipment: The specific equipment type to filter by.
    """
    from .tools.listing_tools import find_equipment_manuals as _fn
    return await _fn(maker, model, equipment)
