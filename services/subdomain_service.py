"""
Subdomain enumeration service.

Uses only PASSIVE sources (Certificate Transparency logs via crt.sh)
rather than active brute-forcing, so this feature can run safely by
default without generating load against the target's infrastructure.
"""

from __future__ import annotations

import logging
from typing import Any

import requests

logger = logging.getLogger("recon_tool")

CRTSH_URL = "https://crt.sh/?q=%25.{domain}&output=json"


def enumerate_subdomains(hostname: str, user_agent: str, timeout: int) -> dict[str, Any]:
    """Enumerate subdomains passively using certificate transparency logs (crt.sh)."""
    result: dict[str, Any] = {"status": "success", "subdomains": [], "source": "crt.sh", "error": None}

    try:
        response = requests.get(
            CRTSH_URL.format(domain=hostname),
            headers={"User-Agent": user_agent},
            timeout=timeout + 7,  # crt.sh can be slow
        )
        if response.status_code != 200:
            result["status"] = "error"
            result["error"] = f"crt.sh استجاب برمز غير متوقع: {response.status_code}"
            return result

        entries = response.json()
        found: set[str] = set()
        for entry in entries:
            name_value = entry.get("name_value", "")
            for line in name_value.split("\n"):
                line = line.strip().lower()
                if line and not line.startswith("*.") and hostname in line:
                    found.add(line)
                elif line.startswith("*."):
                    found.add(line[2:])

        result["subdomains"] = sorted(found)
        if not found:
            result["status"] = "no_records"
            result["error"] = "لم يتم العثور على نطاقات فرعية عبر Certificate Transparency."

    except requests.exceptions.RequestException as exc:
        logger.warning("Subdomain enumeration failed for %s: %s", hostname, exc)
        result["status"] = "error"
        result["error"] = f"تعذر الوصول إلى مصدر crt.sh: {exc}"
    except ValueError:
        result["status"] = "error"
        result["error"] = "فشل تحليل استجابة crt.sh."

    return result
