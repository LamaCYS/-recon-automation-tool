"""
DNS lookup service.

Queries common DNS record types (A, AAAA, MX, NS, TXT, CNAME, SOA)
using dnspython and returns a structured, JSON-serializable result.
"""

from __future__ import annotations

import logging
from typing import Any

import dns.resolver

logger = logging.getLogger("recon_tool")

RECORD_TYPES = ["A", "AAAA", "MX", "NS", "TXT", "CNAME", "SOA"]


def run_dns_lookup(hostname: str) -> dict[str, Any]:
    """Query a fixed set of DNS record types for the given hostname."""
    result: dict[str, Any] = {"status": "success", "records": {}, "error": None}

    resolver = dns.resolver.Resolver()
    resolver.timeout = 5
    resolver.lifetime = 5

    any_found = False
    for record_type in RECORD_TYPES:
        try:
            answers = resolver.resolve(hostname, record_type)
            result["records"][record_type] = [rdata.to_text() for rdata in answers]
            any_found = True
        except dns.resolver.NoAnswer:
            result["records"][record_type] = []
        except dns.resolver.NXDOMAIN:
            result["status"] = "not_found"
            result["error"] = "النطاق غير موجود (NXDOMAIN)."
            return result
        except Exception as exc:
            logger.debug("DNS %s lookup failed for %s: %s", record_type, hostname, exc)
            result["records"][record_type] = []

    if not any_found:
        result["status"] = "no_records"
        result["error"] = "لم يتم العثور على أي سجلات DNS شائعة."

    return result
