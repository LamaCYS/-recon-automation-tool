"""
Application configuration module.

Centralizes all configuration values for the Recon Automation Tool.
Values can be overridden via environment variables (see .env.example).
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class Config:
    """Base configuration shared across environments."""

    # Flask
    SECRET_KEY: str = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    DEBUG: bool = os.environ.get("FLASK_DEBUG", "false").lower() == "true"

    # Paths
    REPORTS_DIR: Path = BASE_DIR / "reports"
    DATA_DIR: Path = BASE_DIR / "data"
    HISTORY_FILE: Path = DATA_DIR / "history.json"
    LOG_DIR: Path = BASE_DIR / "logs"

    # Networking / recon behavior
    REQUEST_TIMEOUT: int = int(os.environ.get("REQUEST_TIMEOUT", 8))
    USER_AGENT: str = os.environ.get(
        "RECON_USER_AGENT",
        "ReconAutomationTool/1.0 (+https://github.com/; educational-use-only)",
    )
    MAX_HISTORY_ITEMS: int = int(os.environ.get("MAX_HISTORY_ITEMS", 100))

    # Directory discovery wordlist (kept intentionally small & non-intrusive;
    # only common, harmless, publicly-documented paths).
    COMMON_PATHS = [
        "admin",
        "login",
        "api",
        "backup",
        "config",
        "dashboard",
        "uploads",
        "static",
        "assets",
        "test",
        "dev",
        "old",
        ".git",
        "server-status",
        "phpinfo.php",
        "wp-admin",
        "wp-login.php",
        ".env",
        "sitemap.xml",
    ]

    # Rate limiting for directory discovery (seconds between requests)
    SCAN_DELAY: float = float(os.environ.get("SCAN_DELAY", 0.2))


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}


def get_config(env: str | None = None):
    """Return the configuration class matching the given environment name."""
    env = env or os.environ.get("FLASK_ENV", "default")
    return config_map.get(env, DevelopmentConfig)
