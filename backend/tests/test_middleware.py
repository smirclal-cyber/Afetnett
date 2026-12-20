import pytest
from fastapi.testclient import TestClient
from app.main import app, _safe_request_id


@pytest.fixture
def client():
    return TestClient(app)


def test_cors_allows_configured_local_origin(client):
    res = client.get("/api/v1/health", headers={"Origin": "http://localhost"})
    assert res.status_code == 200
    assert res.headers["access-control-allow-origin"] == "http://localhost"


def test_cors_rejects_unknown_origin(client):
    res = client.get("/api/v1/health", headers={"Origin": "https://evil.example.com"})
    assert res.status_code == 200
    assert "access-control-allow-origin" not in res.headers


def test_security_headers_present(client):
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    assert res.headers["x-content-type-options"] == "nosniff"
    assert res.headers["x-frame-options"] == "DENY"
    assert res.headers["referrer-policy"] == "strict-origin-when-cross-origin"


def test_request_id_header(client):
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    assert "x-request-id" in res.headers
    assert res.headers["x-request-id"] != ""


def test_request_id_echoed(client):
    custom_id = "test-request-123"
    res = client.get("/api/v1/health", headers={"X-Request-ID": custom_id})
    assert res.status_code == 200
    assert res.headers["x-request-id"] == custom_id


def test_request_id_sanitizes_invalid_header(client):
    bad_id = "bad\r\ninjected header value!"
    assert _safe_request_id(bad_id) != bad_id
    res = client.get("/api/v1/health", headers={"X-Request-ID": "invalid!@#id"})
    assert res.status_code == 200
    assert res.headers["x-request-id"] != "invalid!@#id"


def test_unknown_route_returns_404(client):
    res = client.get("/api/v1/nonexistent-route-that-does-not-exist")
    assert res.status_code == 404


def test_global_exception_handler_returns_500_with_request_id():
    import asyncio
    import json
    from fastapi import Request
    from app.main import global_exception_handler

    scope = {
        "type": "http",
        "method": "GET",
        "path": "/boom",
        "headers": [],
        "query_string": b"",
        "client": ("testclient", 50000),
        "server": ("testserver", 80),
        "scheme": "http",
        "root_path": "",
        "state": {"request_id": "req-state-42"},
    }
    response = asyncio.run(global_exception_handler(Request(scope), RuntimeError("boom")))
    assert response.status_code == 500
    assert response.headers["x-request-id"] == "req-state-42"
    assert response.headers["x-content-type-options"] == "nosniff"
    body = json.loads(response.body)
    assert body == {"detail": "Sunucu hatası oluştu", "request_id": "req-state-42"}


def test_health_still_works(client):
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}
