"""
HTTP-based recon services.

Includes:
- HTTP header collection
- robots.txt retrieval
- security.txt retrieval (RFC 9116, checked at both well-known locations)
- lightweight technology detection based on headers + HTML markers
"""

from __future__ import annotations

import logging
import re
from typing import Any

import requests

logger = logging.getLogger("recon_tool")

TECH_SIGNATURES: dict[str, list[str]] = {
    "WordPress": [r"wp-content", r"wp-includes", r"/wp-json/"],
    "Drupal": [r"Drupal.settings", r"/sites/default/files/"],
    "Joomla": [r"/media/jui/", r"Joomla!"],
    "React": [r"__NEXT_DATA__|react-root|data-reactroot"],
    "Next.js": [r"__NEXT_DATA__|_next/static"],
    "Vue.js": [r"data-v-app|vue.js"],
    "Angular": [r"ng-version"],
    "Bootstrap": [r"bootstrap(\.min)?\.css|bootstrap(\.min)?\.js"],
    "jQuery": [r"jquery(\.min)?\.js"],
    "Laravel": [r"laravel_session"],
    "Django": [r"csrfmiddlewaretoken"],
    "Nginx": [r"nginx"],
    "Apache": [r"apache"],
    "Cloudflare": [r"cloudflare"],
}


def _build_session(user_agent: str) -> requests.Session:
    session = requests.Session()
    session.headers.update({"User-Agent": user_agent})
    return session


def get_http_headers(target_url: str, user_agent: str, timeout: int) -> dict[str, Any]:
    """Fetch response headers (and basic metadata) for the target URL."""
    result: dict[str, Any] = {"status": "success", "data": {}, "error": None}
    session = _build_session(user_agent)

    try:
        response = session.get(target_url, timeout=timeout, allow_redirects=True)
        result["data"] = {
            "final_url": response.url,
            "status_code": response.status_code,
            "headers": dict(response.headers),
            "redirect_chain": [r.url for r in response.history],
            "server": response.headers.get("Server"),
            "content_type": response.headers.get("Content-Type"),
        }
        # Stash body text for reuse by tech detection (not persisted directly).
        result["_body"] = response.text[:200_000]
    except requests.exceptions.SSLError as exc:
        result["status"] = "error"
        result["error"] = f"خطأ SSL أثناء الاتصال: {exc}"
    except requests.exceptions.RequestException as exc:
        result["status"] = "error"
        result["error"] = f"تعذر الاتصال بالهدف: {exc}"

    return result


def get_robots_txt(target_url: str, user_agent: str, timeout: int) -> dict[str, Any]:
    """Fetch and return the contents of robots.txt, if present."""
    result: dict[str, Any] = {"status": "success", "found": False, "content": None, "error": None}
    session = _build_session(user_agent)
    url = target_url.rstrip("/") + "/robots.txt"

    try:
        response = session.get(url, timeout=timeout)
        if response.status_code == 200 and response.text.strip():
            result["found"] = True
            result["content"] = response.text[:10_000]
        else:
            result["status"] = "not_found"
    except requests.exceptions.RequestException as exc:
        result["status"] = "error"
        result["error"] = str(exc)

    return result


def get_security_txt(target_url: str, user_agent: str, timeout: int) -> dict[str, Any]:
    """Fetch security.txt per RFC 9116 (checks /.well-known/ first, then root)."""
    result: dict[str, Any] = {
        "status": "success",
        "found": False,
        "content": None,
        "location": None,
        "error": None,
    }
    session = _build_session(user_agent)
    base = target_url.rstrip("/")

    for path in ["/.well-known/security.txt", "/security.txt"]:
        try:
            response = session.get(base + path, timeout=timeout)
            if response.status_code == 200 and response.text.strip():
                result["found"] = True
                result["content"] = response.text[:5_000]
                result["location"] = path
                return result
        except requests.exceptions.RequestException as exc:
            result["error"] = str(exc)

    if not result["found"]:
        result["status"] = "not_found"

    return result


def detect_technologies(headers: dict[str, str], body: str) -> dict[str, Any]:
    """Lightweight technology fingerprinting based on headers + HTML body."""
    detected: list[str] = []
    haystack = " ".join([f"{k}:{v}" for k, v in headers.items()]) + " " + (body or "")

    for tech, patterns in TECH_SIGNATURES.items():
        for pattern in patterns:
            if re.search(pattern, haystack, re.IGNORECASE):
                detected.append(tech)
                break

    powered_by = headers.get("X-Powered-By")
    if powered_by:
        detected.append(f"X-Powered-By: {powered_by}")

    return {"status": "success", "detected": sorted(set(detected)), "error": None}
