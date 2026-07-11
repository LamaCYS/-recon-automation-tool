"""
Recon orchestrator.

Coordinates the individual recon service modules, aggregates their
results into a single scan_result dictionary, and handles per-module
error isolation so that a failure in one module (e.g. WHOIS timeout)
never prevents the rest of the scan from completing.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

from services import dns_service, http_service, ssl_service, subdomain_service, whois_service
from services.directory_service import discover_directories

logger = logging.getLogger("recon_tool")


def run_full_recon(
    target_url: str,
    hostname: str,
    config: Any,
    include_directory_scan: bool = False,
    include_subdomains: bool = True,
) -> dict[str, Any]:
    """
    Run all enabled recon modules against the given target and return
    a single aggregated, JSON-serializable result dictionary.
    """
    scan_result: dict[str, Any] = {
        "target": target_url,
        "hostname": hostname,
        "started_at": datetime.utcnow().isoformat() + "Z",
        "modules": {},
    }

    logger.info("Starting recon scan for %s", target_url)

    # --- WHOIS -----------------------------------------------------
    scan_result["modules"]["whois"] = _safe_run(whois_service.run_whois_lookup, hostname)

    # --- DNS ---------------------------------------------------------
    scan_result["modules"]["dns"] = _safe_run(dns_service.run_dns_lookup, hostname)

    # --- HTTP headers (also feeds tech detection) -------------------
    headers_result = _safe_run(
        http_service.get_http_headers, target_url, config.USER_AGENT, config.REQUEST_TIMEOUT
    )
    body = headers_result.pop("_body", "") if isinstance(headers_result, dict) else ""
    scan_result["modules"]["http_headers"] = headers_result

    # --- SSL certificate ---------------------------------------------
    scan_result["modules"]["ssl_certificate"] = _safe_run(
        ssl_service.get_ssl_certificate_info, hostname, config.REQUEST_TIMEOUT
    )

    # --- Technology detection ----------------------------------------
    if headers_result.get("status") == "success":
        raw_headers = headers_result.get("data", {}).get("headers", {})
    else:
        raw_headers = {}
    scan_result["modules"]["technology_detection"] = _safe_run(
        http_service.detect_technologies, raw_headers, body
    )

    # --- robots.txt ----------------------------------------------------
    scan_result["modules"]["robots_txt"] = _safe_run(
        http_service.get_robots_txt, target_url, config.USER_AGENT, config.REQUEST_TIMEOUT
    )

    # --- security.txt ----------------------------------------------------
    scan_result["modules"]["security_txt"] = _safe_run(
        http_service.get_security_txt, target_url, config.USER_AGENT, config.REQUEST_TIMEOUT
    )

    # --- Subdomain enumeration (passive, default ON) --------------------
    if include_subdomains:
        scan_result["modules"]["subdomain_enumeration"] = _safe_run(
            subdomain_service.enumerate_subdomains, hostname, config.USER_AGENT, config.REQUEST_TIMEOUT
        )

    # --- Directory discovery (opt-in, off by default) --------------------
    if include_directory_scan:
        scan_result["modules"]["directory_discovery"] = _safe_run(
            discover_directories,
            target_url,
            config.COMMON_PATHS,
            config.USER_AGENT,
            config.REQUEST_TIMEOUT,
            config.SCAN_DELAY,
        )

    scan_result["completed_at"] = datetime.utcnow().isoformat() + "Z"
    logger.info("Completed recon scan for %s", target_url)
    return scan_result


def _safe_run(func, *args, **kwargs) -> dict[str, Any]:
    """Execute a recon module and isolate any unexpected exception."""
    try:
        return func(*args, **kwargs)
    except Exception as exc:  # noqa: BLE001 - intentional broad catch for isolation
        logger.exception("Recon module %s crashed: %s", func.__name__, exc)
        return {"status": "error", "error": f"حدث خطأ غير متوقع: {exc}"}
