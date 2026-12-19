"""MSSQL test yardımcıları.

Gerçek SQL Server yalnızca MSSQL_TEST_URL ortam değişkeni verildiğinde kullanılır;
aksi halde MSSQL testleri atlanır. Testler yalnızca MSSQL_TEST_DATABASE adlı
veritabanına dokunur ve çalıştırdıkları satırları kendileri siler.
"""

import os

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

DEFAULT_URL = (
    r"mssql+pyodbc://@.\SQLEXPRESS/AFETNETT_TEST"
    "?driver=ODBC+Driver+18+for+SQL+Server&Trusted_Connection=yes&TrustServerCertificate=yes"
)


def url():
    return os.getenv("MSSQL_TEST_URL") or DEFAULT_URL


def available():
    """Sunucu erişilebilir mi? Erişilemezse testler atlanır, başarısız sayılmaz."""
    if os.getenv("MSSQL_SKIP"):
        return False
    try:
        engine = create_engine(url(), pool_pre_ping=True)
        with engine.connect():
            pass
        engine.dispose()
        return True
    except Exception:
        return False


requires_mssql = pytest.mark.skipif(
    not available(), reason="SQL Server erişilemiyor (MSSQL_TEST_URL ayarlayın)"
)


def engine():
    return create_engine(url(), pool_pre_ping=True)


def clear(target):
    """Test veritabanındaki satırları yabancı anahtar sırasına göre siler."""
    with target.begin() as conn:
        for table in reversed(_tables()):
            conn.execute(text("DELETE FROM [" + table.name + "]"))


def _tables():
    from app import operations  # noqa: F401
    from app.api import geo  # noqa: F401
    from app.db import Base

    return Base.metadata.sorted_tables


def database_name():
    return make_url(url()).database
