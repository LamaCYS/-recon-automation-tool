"""
Directory discovery service (optional).

Checks a small, curated list of common/publicly-documented paths
against the target and reports which ones respond. This is
intentionally NOT a full brute-force scanner: the wordlist is short,
requests are rate-limited (config.SCAN_DELAY), and this feature only
runs when the user explicitly opts in from the UI. It exists to
demonstrate the *technique*, not to replace dedicated tools like
gobuster/ffuf/dirsearch.
"""

from __future__ import annotations

import logging
import time
from typing import Any

import requests

logger = logging.getLogger("recon_tool")


def discover_directories(
    target_url: str,
    wordlist: list[str],
    user_agent: str,
    timeout: int,
    delay: float,
) -> dict[str, Any]:
    """Check a curated list of common paths against the target URL."""
    result: dict[str, Any] = {"status": "success", "found": [], "checked": 0, "error": None}
    session = requests.Session()
    session.headers.update({"User-Agent": user_agent})
    base = target_url.rstrip("/")

    try:
        for path in wordlist:
            url = f"{base}/{path.lstrip('/')}"
            try:
                response = session.get(url, timeout=timeout, allow_redirects=False)
                result["checked"] += 1
                if response.status_code in (200, 201, 204, 301, 302, 401, 403):
                    result["found"].append(
                        {"path": f"/{path.lstrip('/')}", "status_code": response.status_code}
                    )
            except requests.exceptions.RequestException:
                result["checked"] += 1
            time.sleep(delay)

        if not result["found"]:
            result["status"] = "no_records"
            result["error"] = "لم يتم العثور على مسارات شائعة مكشوفة."

    except Exception as exc:  # defensive: never let this feature crash the app
        logger.error("Directory discovery failed for %s: %s", target_url, exc)
        result["status"] = "error"
        result["error"] = str(exc)

    return result
