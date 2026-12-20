"""Backend baslatma guvenirligi icin regresyon testleri.

Kapsar:
- lifespan'in FastAPI constructoru ile bagli oldugu ve baslangic/kapanis
  olaylarinin gercekten tetiklendi oldugu.
- initialize(engine)'in uygulama acilisinda calistigi.
- Statik frontend mount'un calismasi.
- Tum API router kayitlarinin acilista sorunsuz oldugu.
- Request ID middleware ve global exception handler'in gercek hata
  senaryolarinda davranisi.

Not: tests/conftest.py'de 'client' adinda bir fixture tanimli degil
(dosya sadece JWT_SECRET'i sabitler). Bu dosya kendi TestClient'ini
kendi olusturur; diger test dosyalarina mudehale etmez.
"""

import tempfile
from contextlib import contextmanager
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import app.main as main_mod
from app.main import app, _lifespan_events
from app.db import Base, get_db


@contextmanager
def make_client(tmp_path: Path, monkeypatch=None):
    """Gecici bir SQLite veritabanina bagli TestClient olusturur."""
    e = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(e)
    S = sessionmaker(bind=e)

    def dep():
        with S() as s:
            yield s

    if monkeypatch is not None:
        monkeypatch.setattr(main_mod, "engine", e)
    app.dependency_overrides[get_db] = dep
    client = TestClient(app)
    try:
        yield client
    finally:
        app.dependency_overrides.clear()
        e.dispose()


def test_lifespan_startup_and_shutdown_events_fire(tmp_path, monkeypatch):
    _lifespan_events.clear()
    e = create_engine(
        f"sqlite:///{tmp_path / 'lifespan.db'}",
        connect_args={"check_same_thread": False},
    )
    monkeypatch.setattr(main_mod, "engine", e)
    try:
        with TestClient(app) as client:
            assert _lifespan_events == ["startup"]
            r = client.get("/api/v1/health")
            assert r.status_code == 200
        assert _lifespan_events == ["startup", "shutdown"]
    finally:
        e.dispose()


def test_initialize_runs_on_startup_without_error(tmp_path, monkeypatch):
    """initialize(engine) baslangicta izole bir veritabaninda hata vermeden calisir."""
    _lifespan_events.clear()
    e = create_engine(
        f"sqlite:///{tmp_path / 'init.db'}",
        connect_args={"check_same_thread": False},
    )
    monkeypatch.setattr(main_mod, "engine", e)
    try:
        with TestClient(app) as client:
            r = client.get("/api/v1/health")
            assert r.status_code == 200
            assert "startup" in _lifespan_events
        assert "shutdown" in _lifespan_events
    finally:
        e.dispose()


def test_static_frontend_mount_serves_index(tmp_path):
    with make_client(tmp_path) as client:
        r = client.get("/")
        assert r.status_code == 200
        assert "text/html" in r.headers.get("content-type", "")
        assert "AFETNET" in r.text


def test_static_frontend_mount_serves_asset(tmp_path):
    with make_client(tmp_path) as client:
        r = client.get("/style.css")
        assert r.status_code == 200
        assert "text/css" in r.headers.get("content-type", "")


def test_all_api_routers_registered(tmp_path):
    with make_client(tmp_path) as client:
        schema = client.get("/openapi.json").json()
        paths = schema["paths"]
        expected = [
            "/api/v1/health",
            "/api/v1/auth/register",
            "/api/v1/auth/login",
            "/api/v1/auth/me",
            "/api/v1/disasters",
            "/api/v1/reports",
            "/api/v1/users",
        ]
        for path in expected:
            assert path in paths, f"Router kaydi eksik: {path}"


def test_request_id_header_on_normal_response(tmp_path):
    with make_client(tmp_path) as client:
        r = client.get("/api/v1/health")
        assert r.status_code == 200
        request_id = r.headers.get("X-Request-ID")
        assert request_id, "X-Request-ID basligi eksik"


def test_global_exception_handler_and_request_id(tmp_path, monkeypatch):
    import asyncio
    import json

    from app.main import global_exception_handler
    from fastapi import Request

    # Normal yanıtta istek kimliği bulunur.
    with make_client(tmp_path, monkeypatch) as client:
        r = client.get("/api/v1/health")
        assert r.status_code == 200
        assert r.headers.get("X-Request-ID"), "X-Request-ID basligi eksik"

    # Global exception handler direkt olarak cagrilip donen format dogrulanir.
    scope = {
        "type": "http",
        "method": "GET",
        "path": "/test",
        "headers": [],
        "query_string": b"",
        "client": ("testclient", 50000),
        "server": ("testserver", 80),
        "scheme": "http",
        "root_path": "",
        "state": {"request_id": "startup-test-id"},
    }
    request = Request(scope)
    response = asyncio.run(global_exception_handler(request, RuntimeError("simulated unhandled error")))
    assert response.status_code == 500
    assert response.headers.get("X-Request-ID") == "startup-test-id"
    body = json.loads(response.body)
    assert body["detail"] == "Sunucu hatası oluştu"
    assert body["request_id"] == "startup-test-id"
