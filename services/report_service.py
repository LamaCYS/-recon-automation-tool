"""
Report generation & history management service.

Handles:
- Persisting each scan result as a JSON file under /reports
- Maintaining a rolling history log (data/history.json)
- Exporting a given scan result to PDF and CSV
"""

from __future__ import annotations

import csv
import json
import logging
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

logger = logging.getLogger("recon_tool")


def generate_scan_id() -> str:
    return uuid.uuid4().hex[:12]


def save_json_report(reports_dir: Path, scan_id: str, scan_result: dict[str, Any]) -> Path:
    """Persist the full scan result as a JSON file and return its path."""
    reports_dir.mkdir(parents=True, exist_ok=True)
    file_path = reports_dir / f"{scan_id}.json"
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(scan_result, f, ensure_ascii=False, indent=2, default=str)
    return file_path


def load_json_report(reports_dir: Path, scan_id: str) -> dict[str, Any] | None:
    file_path = reports_dir / f"{scan_id}.json"
    if not file_path.exists():
        return None
    with open(file_path, encoding="utf-8") as f:
        return json.load(f)


def append_history(history_file: Path, entry: dict[str, Any], max_items: int) -> None:
    """Append a scan summary entry to the rolling history log."""
    history_file.parent.mkdir(parents=True, exist_ok=True)
    history: list[dict[str, Any]] = []

    if history_file.exists():
        try:
            with open(history_file, encoding="utf-8") as f:
                history = json.load(f)
        except (json.JSONDecodeError, OSError):
            history = []

    history.insert(0, entry)
    history = history[:max_items]

    with open(history_file, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2, default=str)


def load_history(history_file: Path) -> list[dict[str, Any]]:
    if not history_file.exists():
        return []
    try:
        with open(history_file, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def export_to_csv(reports_dir: Path, scan_id: str, scan_result: dict[str, Any]) -> Path:
    """Flatten the scan result into a simple key/value CSV file."""
    file_path = reports_dir / f"{scan_id}.csv"

    rows: list[tuple[str, str]] = []

    def flatten(prefix: str, value: Any) -> None:
        if isinstance(value, dict):
            for k, v in value.items():
                flatten(f"{prefix}.{k}" if prefix else k, v)
        elif isinstance(value, list):
            rows.append((prefix, "; ".join(str(v) for v in value) if value else ""))
        else:
            rows.append((prefix, "" if value is None else str(value)))

    flatten("", scan_result)

    with open(file_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["Field", "Value"])
        writer.writerows(rows)

    return file_path


def _kv_table(data: dict[str, Any], styles) -> Table:
    rows = [["Field", "Value"]]
    for k, v in data.items():
        if isinstance(v, (list, dict)):
            v = json.dumps(v, ensure_ascii=False, default=str)
        rows.append([str(k), Paragraph(str(v), styles["Cell"])])

    table = Table(rows, colWidths=[5 * cm, 11 * cm])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0d1117")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
            ]
        )
    )
    return table


def export_to_pdf(reports_dir: Path, scan_id: str, scan_result: dict[str, Any]) -> Path:
    """Render the scan result as a structured PDF report."""
    file_path = reports_dir / f"{scan_id}.pdf"

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Cell", fontSize=8, leading=10, wordWrap="CJK"))
    styles.add(
        ParagraphStyle(
            name="SectionTitle",
            fontSize=13,
            spaceBefore=14,
            spaceAfter=6,
            textColor=colors.HexColor("#0d1117"),
        )
    )

    doc = SimpleDocTemplate(str(file_path), pagesize=A4, title=f"Recon Report - {scan_id}")
    story: list[Any] = []

    story.append(Paragraph("Recon Automation Tool — Scan Report", styles["Title"]))
    story.append(
        Paragraph(
            f"Target: {scan_result.get('target')} &nbsp;|&nbsp; "
            f"Scan ID: {scan_id} &nbsp;|&nbsp; "
            f"Generated: {datetime.utcnow().isoformat()}Z",
            styles["Normal"],
        )
    )
    story.append(Spacer(1, 12))

    modules = scan_result.get("modules", {})
    for module_name, module_data in modules.items():
        story.append(Paragraph(module_name.replace("_", " ").title(), styles["SectionTitle"]))
        if isinstance(module_data, dict):
            story.append(_kv_table(module_data, styles))
        else:
            story.append(Paragraph(str(module_data), styles["Normal"]))
        story.append(Spacer(1, 8))

    doc.build(story)
    return file_path
