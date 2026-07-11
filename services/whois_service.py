"""
WHOIS lookup service.

Wraps python-whois to return a clean, JSON-serializable dictionary and
to gracefully handle lookup failures (missing WHOIS server, rate
limiting, privacy-protected records, etc.).
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

import whois

logger = logging.getLogger("recon_tool")


def _serialize(value: Any) -> Any:
    """Convert datetimes / lists-of-datetimes into JSON-friendly values."""
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, list):
        return [_serialize(v) for v in value]
    return value


def run_whois_lookup(hostname: str) -> dict[str, Any]:
    """Perform a WHOIS lookup for the given hostname."""
    result: dict[str, Any] = {"status": "success", "data": {}, "error": None}

    try:
        record = whois.whois(hostname)

        if not record or not record.domain_name:
            result["status"] = "not_found"
            result["error"] = "لم يتم العثور على بيانات WHOIS لهذا النطاق."
            return result

        result["data"] = {
            "domain_name": _serialize(record.domain_name),
            "registrar": record.registrar,
            "whois_server": record.whois_server,
            "creation_date": _serialize(record.creation_date),
            "expiration_date": _serialize(record.expiration_date),
            "updated_date": _serialize(record.updated_date),
            "name_servers": _serialize(record.name_servers),
            "status": _serialize(record.status),
            "emails": _serialize(record.emails),
            "org": record.org,
            "country": record.country,
        }
    except Exception as exc:  # WHOIS servers fail in many unpredictable ways
        logger.warning("WHOIS lookup failed for %s: %s", hostname, exc)
        result["status"] = "error"
        result["error"] = f"تعذر تنفيذ WHOIS lookup: {exc}"

    return result
