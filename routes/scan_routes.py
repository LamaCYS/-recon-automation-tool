"""
Scan-related routes: submitting a new scan, viewing results, browsing
history, and downloading reports (JSON/PDF/CSV).
"""

from __future__ import annotations

import logging

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    send_file,
    url_for,
)

from services import report_service
from services.recon_orchestrator import run_full_recon
from utils.validators import validate_target

scan_bp = Blueprint("scan", __name__)
logger = logging.getLogger("recon_tool")


@scan_bp.route("/scan", methods=["POST"])
def start_scan():
    config = current_app.config["APP_CONFIG"]

    raw_target = request.form.get("target", "")
    include_dirs = request.form.get("include_directory_scan") == "on"

    validation = validate_target(raw_target)
    if not validation.is_valid:
        flash(validation.error, "danger")
        return redirect(url_for("main.home"))

    try:
        scan_result = run_full_recon(
            target_url=validation.normalized_target,
            hostname=validation.hostname,
            config=config,
            include_directory_scan=include_dirs,
        )
    except Exception as exc:  # defensive top-level guard
        logger.exception("Unhandled error during scan of %s: %s", raw_target, exc)
        flash("حدث خطأ غير متوقع أثناء تنفيذ الفحص. الرجاء المحاولة لاحقًا.", "danger")
        return redirect(url_for("main.home"))

    scan_id = report_service.generate_scan_id()
    report_service.save_json_report(config.REPORTS_DIR, scan_id, scan_result)

    report_service.append_history(
        config.HISTORY_FILE,
        {
            "scan_id": scan_id,
            "target": scan_result["target"],
            "hostname": scan_result["hostname"],
            "started_at": scan_result["started_at"],
            "completed_at": scan_result.get("completed_at"),
        },
        config.MAX_HISTORY_ITEMS,
    )

    return redirect(url_for("scan.view_results", scan_id=scan_id))


@scan_bp.route("/results/<scan_id>")
def view_results(scan_id: str):
    config = current_app.config["APP_CONFIG"]
    scan_result = report_service.load_json_report(config.REPORTS_DIR, scan_id)
    if scan_result is None:
        abort(404)
    return render_template("results.html", scan_id=scan_id, result=scan_result)


@scan_bp.route("/history")
def history():
    config = current_app.config["APP_CONFIG"]
    items = report_service.load_history(config.HISTORY_FILE)
    return render_template("history.html", items=items)


@scan_bp.route("/download/<scan_id>/<fmt>")
def download_report(scan_id: str, fmt: str):
    config = current_app.config["APP_CONFIG"]
    scan_result = report_service.load_json_report(config.REPORTS_DIR, scan_id)
    if scan_result is None:
        abort(404)

    if fmt == "json":
        path = config.REPORTS_DIR / f"{scan_id}.json"
    elif fmt == "csv":
        path = report_service.export_to_csv(config.REPORTS_DIR, scan_id, scan_result)
    elif fmt == "pdf":
        path = report_service.export_to_pdf(config.REPORTS_DIR, scan_id, scan_result)
    else:
        abort(400, "صيغة غير مدعومة. الصيغ المتاحة: json, csv, pdf")

    return send_file(path, as_attachment=True, download_name=f"recon_{scan_id}.{fmt}")


@scan_bp.route("/api/scan/<scan_id>")
def api_scan_result(scan_id: str):
    """JSON API endpoint for programmatic access to a stored scan result."""
    config = current_app.config["APP_CONFIG"]
    scan_result = report_service.load_json_report(config.REPORTS_DIR, scan_id)
    if scan_result is None:
        return jsonify({"error": "Scan not found"}), 404
    return jsonify(scan_result)
