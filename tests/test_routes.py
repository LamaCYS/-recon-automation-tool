"""Integration tests for Flask routes (no live network calls)."""

import pytest

from app import create_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    app = create_app("development")
    # Redirect reports/history to a temp directory for isolated test runs.
    config = app.config["APP_CONFIG"]
    config.REPORTS_DIR = tmp_path / "reports"
    config.DATA_DIR = tmp_path / "data"
    config.HISTORY_FILE = config.DATA_DIR / "history.json"
    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200


def test_about_page(client):
    response = client.get("/about")
    assert response.status_code == 200


def test_documentation_page(client):
    response = client.get("/documentation")
    assert response.status_code == 200


def test_history_page_empty(client):
    response = client.get("/history")
    assert response.status_code == 200


def test_404_page(client):
    response = client.get("/this-route-does-not-exist")
    assert response.status_code == 404


def test_scan_rejects_invalid_target(client):
    response = client.post("/scan", data={"target": "localhost"}, follow_redirects=True)
    assert response.status_code == 200  # redirected back to home with flash message


def test_scan_rejects_empty_target(client):
    response = client.post("/scan", data={"target": ""}, follow_redirects=True)
    assert response.status_code == 200


def test_results_404_for_unknown_scan_id(client):
    response = client.get("/results/does-not-exist")
    assert response.status_code == 404


def test_api_scan_404_for_unknown_scan_id(client):
    response = client.get("/api/scan/does-not-exist")
    assert response.status_code == 404
