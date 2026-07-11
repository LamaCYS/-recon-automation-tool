"""
Recon Automation Tool — Application entry point.

Educational reconnaissance automation tool for AUTHORIZED web
application security testing. See README.md for the full disclaimer.
"""

from __future__ import annotations

import logging
import os

from dotenv import load_dotenv
from flask import Flask, render_template

from config import get_config
from utils.logger import setup_logger

load_dotenv()


def create_app(env: str | None = None) -> Flask:
    """Application factory."""
    app = Flask(__name__)
    config = get_config(env)
    app.config.from_object(config)
    app.config["APP_CONFIG"] = config  # expose full config object (paths, etc.)

    setup_logger("recon_tool", config.LOG_DIR, level=logging.DEBUG if config.DEBUG else logging.INFO)
    logger = logging.getLogger("recon_tool")

    # Ensure required directories exist at startup.
    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)

    # --- Blueprints -------------------------------------------------
    from routes.main_routes import main_bp
    from routes.scan_routes import scan_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(scan_bp)

    # --- Error handlers -----------------------------------------------
    @app.errorhandler(404)
    def not_found(_error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(_error):
        logger.exception("Internal server error")
        return render_template("errors/500.html"), 500

    logger.info("Recon Automation Tool initialized (debug=%s)", config.DEBUG)
    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=app.config["DEBUG"])
