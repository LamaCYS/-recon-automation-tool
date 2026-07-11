"""
SSL/TLS certificate inspection service.

Connects to the target host on port 443 and extracts certificate
metadata (issuer, subject, validity dates, SANs) without performing
any active exploitation or downgrade attempts.
"""

from __future__ import annotations

import logging
import socket
import ssl
from datetime import datetime
from typing import Any

logger = logging.getLogger("recon_tool")

DATE_FORMAT = "%b %d %H:%M:%S %Y %Z"


def _name_to_dict(name_tuple) -> dict[str, str]:
    return {k: v for entry in name_tuple for k, v in entry}


def get_ssl_certificate_info(hostname: str, timeout: int, port: int = 443) -> dict[str, Any]:
    """Retrieve and parse the SSL/TLS certificate presented by hostname:port."""
    result: dict[str, Any] = {"status": "success", "data": {}, "error": None}

    context = ssl.create_default_context()
    try:
        with socket.create_connection((hostname, port), timeout=timeout) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                cipher = ssock.cipher()
                version = ssock.version()

        not_before = datetime.strptime(cert["notBefore"], DATE_FORMAT)
        not_after = datetime.strptime(cert["notAfter"], DATE_FORMAT)
        days_remaining = (not_after - datetime.utcnow()).days

        san_list = [value for key, value in cert.get("subjectAltName", []) if key == "DNS"]

        result["data"] = {
            "subject": _name_to_dict(cert.get("subject", [])),
            "issuer": _name_to_dict(cert.get("issuer", [])),
            "version": cert.get("version"),
            "serial_number": cert.get("serialNumber"),
            "not_before": not_before.isoformat(),
            "not_after": not_after.isoformat(),
            "days_remaining": days_remaining,
            "expired": days_remaining < 0,
            "subject_alt_names": san_list,
            "tls_protocol": version,
            "cipher_suite": cipher[0] if cipher else None,
        }
    except socket.timeout:
        result["status"] = "error"
        result["error"] = "انتهت مهلة الاتصال أثناء جلب شهادة SSL."
    except ssl.SSLError as exc:
        result["status"] = "error"
        result["error"] = f"خطأ SSL: {exc}"
    except (socket.gaierror, ConnectionRefusedError, OSError) as exc:
        result["status"] = "error"
        result["error"] = f"تعذر إنشاء اتصال آمن (المنفذ 443 قد يكون مغلقًا): {exc}"

    return result
