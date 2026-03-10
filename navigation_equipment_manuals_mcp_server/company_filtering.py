import logging
import time
from typing import Optional

from .config import config
from .db import get_db

logger = logging.getLogger("navigation-equipment-manuals-mcp-server")

ADMIN_COMPANIES = {"admin", "administrator", "superadmin", "syia", "synergy"}
CACHE_TTL = 5 * 60  # 5 minutes in seconds


def should_bypass_imo_filtering(company_name: str) -> bool:
    """Check if IMO filtering should be bypassed for admin companies."""
    lower = company_name.lower()
    return any(admin in lower for admin in ADMIN_COMPANIES)


class CompanyFilterManager:
    """Optimized company filter manager with caching."""

    def __init__(self):
        # cache: { "companyName:dbName": { "imos": set[str], "timestamp": float } }
        self._imo_cache: dict[str, dict] = {}

    async def get_company_imo_set(
        self,
        company_name: str,
        db_name: str,
        mongo_uri: str,
        collection_name: str = "common_group_details",
    ) -> set[str]:
        """Get company IMO set with caching (returns set for O(1) lookups)."""
        cache_key = f"{company_name}:{db_name}"
        cached = self._imo_cache.get(cache_key)
        if cached and (time.time() - cached["timestamp"]) < CACHE_TTL:
            return cached["imos"]

        if not db_name or not mongo_uri or not company_name:
            return set()

        try:
            db = await get_db(mongo_uri, db_name)
            collection = db[collection_name]
            result = await collection.find_one(
                {"$or": [{"companyName": company_name}, {"groupName": company_name}]},
                {"imoList": 1, "imo": 1, "_id": 0},
            )
            imo_set: set[str] = set()
            if result:
                for imo in result.get("imoList", []):
                    imo_set.add(str(imo))
                if result.get("imo"):
                    imo_set.add(str(result["imo"]))

            self._imo_cache[cache_key] = {"imos": imo_set, "timestamp": time.time()}
            return imo_set
        except Exception as e:
            logger.error("Error fetching IMO numbers for company %s: %s", company_name, e)
            return set()

    async def update_typesense_filter_with_company_imos(
        self,
        filter_by: str,
        db_name: Optional[str] = None,
        mongo_uri: Optional[str] = None,
    ) -> str:
        """Update Typesense filter with company IMO numbers."""
        company_name = config.company_name
        if not company_name:
            return filter_by
        if should_bypass_imo_filtering(company_name):
            return filter_by

        final_db = db_name or config.company_db_name
        final_uri = mongo_uri or config.company_db_uri
        if not final_db or not final_uri:
            return filter_by

        try:
            imo_set = await self.get_company_imo_set(company_name, final_db, final_uri)
            if not imo_set:
                if filter_by:
                    return f"{filter_by} && imo:0"
                return "imo:0"
            imo_filter = f"imo:[{','.join(imo_set)}]"
            if filter_by and filter_by.strip():
                return f"{filter_by} && {imo_filter}"
            return imo_filter
        except Exception:
            return filter_by


# Singleton
company_filter = CompanyFilterManager()
