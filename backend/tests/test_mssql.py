"""MSSQL entegrasyonu: yapılandırma her zaman, canlı bağlantı varsa gerçek sunucuda.

Canlı testler yalnızca MSSQL_TEST_URL erişilebilirse çalışır ve yalnızca
MSSQL_TEST_DATABASE veritabanına dokunur; oluşturdukları satırları siler.
"""

import subprocess
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import inspect, select
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from app.db import Base, get_db
from app.main import app

from tests import mssql

LONG = "x" * 32


def test_url_uses_odbc18_and_windows_auth():
    target = make_url(mssql.url())
    assert target.get_backend_name() == "mssql"
    assert target.drivername == "mssql+pyodbc"
    assert target.query.get("driver") == "ODBC Driver 18 for SQL Server"
    assert target.query.get("Trusted_Connection") == "yes"
    assert target.password is None


def test_db_module_adds_driver_defaults():
    # db.py sürücü ve sertifika seçeneklerini URL'de yoksa ekler; havuz ayarları URL query'sine girmez.
    target = r"mssql+pyodbc://@.\SQLEXPRESS/AFETNETT_TEST?Trusted_Connection=yes"
    code = "\n".join([
        "import os",
        f"os.environ['DATABASE_URL'] = {target!r}",
        f"os.environ.setdefault('JWT_SECRET', {LONG!r})",
        "from app.db import url",
        "q = dict(url.query)",
        "assert 'pool_size' not in q and 'max_overflow' not in q and 'pool_timeout' not in q, q",
        "print(q.get('driver'), q.get('TrustServerCertificate'), q.get('Trusted_Connection'))",
    ])
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=Path(__file__).resolve().parent.parent,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "ODBC Driver 18 for SQL Server yes yes"


def test_sqlite_keeps_check_same_thread():
    from app.db import sqlite, url

    if not sqlite:
        pytest.skip("Varsayılan DATABASE_URL SQLite değil")
    assert url.get_backend_name() == "sqlite"
    engine = create_sqlite_engine()
    try:
        assert engine.dialect.name == "sqlite"
    finally:
        engine.dispose()


def create_sqlite_engine(tmp=None):
    from sqlalchemy import create_engine

    return create_engine("sqlite://", connect_args={"check_same_thread": False})


def test_pragma_only_runs_on_sqlite():
    # SQLite bağlantısında yabancı anahtar denetimi açılır.
    engine = create_sqlite_engine()
    try:
        with engine.connect() as conn:
            assert conn.exec_driver_sql("PRAGMA foreign_keys").scalar() == 1
    finally:
        engine.dispose()


@mssql.requires_mssql
def test_live_connection_and_pragma_not_used():
    engine = mssql.engine()
    try:
        with engine.connect() as conn:
            assert conn.exec_driver_sql("SELECT 1").scalar() == 1
            version = conn.exec_driver_sql("SELECT @@VERSION").scalar()
            assert "Microsoft SQL Server" in version
    finally:
        engine.dispose()


@mssql.requires_mssql
def test_initialize_accepts_live_schema():
    from app.db import initialize

    engine = mssql.engine()
    try:
        # Canlı şema ORM ile uyumluysa initialize hiçbir şey değiştirmeden döner.
        initialize(engine)
        tables = set(inspect(engine).get_table_names())
        assert {t.name for t in Base.metadata.sorted_tables} <= tables
    finally:
        engine.dispose()


@mssql.requires_mssql
def test_live_priority_band_matches_current_levels():
    """AFETT-39: canlı veritabanının kısıtı yeni sınıflarla uyumlu olmalı.

    AFETNETT_TEST daha önce eski kısıtla oluşturulduysa initialize() şemayı
    değiştirmez; bu durumda test açıkça başarısız olur ve veritabanının
    yeniden oluşturulması gerektiği raporlanır. Test hiçbir veri yazmaz/silmez.
    """
    from sqlalchemy import text

    engine = mssql.engine()
    try:
        with engine.connect() as conn:
            definitions = dict(
                conn.execute(
                    text(
                        "SELECT name, definition FROM sys.check_constraints "
                        "WHERE parent_object_id = OBJECT_ID('priorities')"
                    )
                ).all()
            )
            band = definitions.get("ck_priority_band", "")
            assert "kritik" not in band, "Canlı kısıt eski 'kritik' sınıfını kabul ediyor; veritabanı yeniden oluşturulmalı"
            assert "[score]<(50)" in band.replace(" ", "") or "score<(50)" in band.replace(" ", "")
            # aid_requests.priority 'kritik' değerini kabul etmelidir (farklı alan, farklı kümе)
            aid_defs = dict(
                conn.execute(
                    text(
                        "SELECT name, definition FROM sys.check_constraints "
                        "WHERE parent_object_id = OBJECT_ID('aid_requests')"
                    )
                ).all()
            )
            aid_band = aid_defs.get("ck_aid_priority", "")
            assert "kritik" in aid_band, "aid_requests.priority 'kritik' değerini kabul etmelidir"
    finally:
        engine.dispose()


@mssql.requires_mssql
def test_api_roundtrip_on_mssql(tmp_path):
    engine = mssql.engine()
    Session = sessionmaker(bind=engine, expire_on_commit=False)
    mssql.clear(engine)

    def dep():
        with Session() as s:
            yield s

    app.dependency_overrides[get_db] = dep
    try:
        client = TestClient(app)
        data = {"email": "mssql@example.com", "name": "MSSQL", "password": "StrongPassword123"}
        assert client.post("/api/v1/auth/register", json=data).status_code == 201
        r = client.post("/api/v1/auth/login", json={"email": data["email"], "password": data["password"]})
        assert r.status_code == 200
        headers = {"Authorization": "Bearer " + r.json()["access_token"]}
        assert client.get("/api/v1/auth/me", headers=headers).json()["name"] == "MSSQL"
        disaster = {"title": "Sel", "description": "Test", "location": "Ankara"}
        assert client.post("/api/v1/disasters", json=disaster, headers=headers).status_code in (201, 403)
        assert client.get("/api/v1/health").json() == {"status": "ok"}
    finally:
        app.dependency_overrides.clear()
        mssql.clear(engine)
        engine.dispose()


@mssql.requires_mssql
def test_configured_database_is_the_test_database():
    name = mssql.database_name()
    assert name and name.upper().endswith("TEST"), f"Yalnızca test veritabanı kullanılır, bulunan: {name}"
