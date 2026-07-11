"""
Input validation utilities.

Ensures that user-supplied domains/URLs are well-formed before any
network operation is attempted, and guards against obviously abusive
input (e.g. localhost / private IP ranges) to reduce misuse risk.
"""

from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass
from urllib.parse import urlparse

import validators

# Hostnames/IP ranges we refuse to scan to reduce the risk of the tool
# being pointed at internal infrastructure without authorization.
_BLOCKED_HOSTS = {"localhost", "127.0.0.1", "0.0.0.0"}

_DOMAIN_RE = re.compile(r"^(?=.{1,253}$)(?!-)[A-Za-z0-9-]{1,63}(?<!-)" r"(\.(?!-)[A-Za-z0-9-]{1,63}(?<!-))+$")


@dataclass
class ValidationResult:
    is_valid: bool
    normalized_target: str | None
    hostname: str | None
    error: str | None = None


def _is_private_ip(host: str) -> bool:
    try:
        ip = ipaddress.ip_address(host)
        return ip.is_private or ip.is_loopback or ip.is_link_local
    except ValueError:
        return False


def validate_target(raw_input: str) -> ValidationResult:
    """
    Validate and normalize a user-supplied domain or URL.

    Accepts either a bare domain ("example.com") or a full URL
    ("https://example.com/path"). Returns a ValidationResult with a
    normalized target (always including a scheme) and the extracted
    hostname for use by individual recon services.
    """
    if not raw_input or not raw_input.strip():
        return ValidationResult(False, None, None, "الحقل فارغ. الرجاء إدخال Domain أو URL.")

    raw_input = raw_input.strip()

    # Add a scheme if missing so urlparse behaves consistently.
    candidate = raw_input if "://" in raw_input else f"https://{raw_input}"

    parsed = urlparse(candidate)
    hostname = parsed.hostname

    if not hostname:
        return ValidationResult(False, None, None, "تعذر التعرف على اسم النطاق (Domain) من المدخل.")

    hostname = hostname.lower()

    if hostname in _BLOCKED_HOSTS or _is_private_ip(hostname):
        return ValidationResult(
            False,
            None,
            None,
            "لا يمكن فحص عناوين محلية أو خاصة (localhost / private IP). "
            "هذه الأداة مخصصة لفحص أنظمة مصرح بها فقط.",
        )

    # Validate as a domain OR as a valid IP address.
    valid_domain = bool(_DOMAIN_RE.match(hostname)) and validators.domain(hostname) is True
    valid_ip = False
    try:
        ipaddress.ip_address(hostname)
        valid_ip = True
    except ValueError:
        pass

    if not (valid_domain or valid_ip):
        return ValidationResult(False, None, None, "صيغة Domain/URL غير صحيحة.")

    normalized = f"{parsed.scheme}://{hostname}"
    if parsed.port:
        normalized += f":{parsed.port}"

    return ValidationResult(True, normalized, hostname, None)
