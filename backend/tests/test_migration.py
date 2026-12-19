"""Migration: eksik tabloları ve sütunları eklemeli, mevcut veriyi korumalı."""
import importlib.util
from pathlib import Path

import sqlite3
from sqlalchemy import create_engine, inspect, text

from app.db import Base, initialize
from app import operations  # noqa: F401
from app.api import geo  # noqa: F401

MIGRATE = Path(__file__).resolve().parent.parent / "migrate_sqlite.py"
LEGACY = """
CREATE TABLE users (id INTEGER PRIMARY KEY, email VARCHAR(254) NOT NULL UNIQUE,
  name VARCHAR(120) NOT NULL, password_hash VARCHAR(512) NOT NULL, role VARCHAR(32) NOT NULL);
CREATE TABLE disasters (id INTEGER PRIMARY KEY, title VARCHAR(160) NOT NULL,
  description TEXT NOT NULL, location VARCHAR(250) NOT NULL);
CREATE TABLE reports (id INTEGER PRIMARY KEY, description TEXT NOT NULL,
  location VARCHAR(250) NOT NULL, status VARCHAR(32) NOT NULL, user_id INTEGER NOT NULL REFERENCES users(id));
INSERT INTO users VALUES (1,'eski@example.com','Eski Kullanıcı','hash','admin');
INSERT INTO disasters VALUES (1,'Eski Sel','kayıt','Ankara');
INSERT INTO reports VALUES (1,'Eski ihbar','Bolu','bekliyor',1);
"""


def load(path):
    spec = importlib.util.spec_from_file_location("migrate_sqlite_under_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def legacy(path):
    conn = sqlite3.connect(path)
    conn.executescript(LEGACY)
    conn.commit()
    conn.close()
    return create_engine(f"sqlite:///{path}")


def test_migrate_legacy_database(tmp_path):
    path = tmp_path / "legacy.db"
    engine = legacy(path)
    try:
        created, added = load(MIGRATE).migrate(engine)
        engine.dispose()

        conn = sqlite3.connect(path)
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        expected = {t.name for t in Base.metadata.sorted_tables}
        assert expected <= tables
        assert created and set(created) <= tables
        assert added == ["reports.disaster_id"]
        assert conn.execute("SELECT id,email,name,role FROM users").fetchall() == [
            (1, "eski@example.com", "Eski Kullanıcı", "admin")
        ]
        assert conn.execute("SELECT id,description,status,user_id,disaster_id FROM reports").fetchall() == [
            (1, "Eski ihbar", "bekliyor", 1, None)
        ]
        assert conn.execute("SELECT * FROM disasters").fetchall() == [(1, "Eski Sel", "kayıt", "Ankara")]
        conn.close()

        # Uygulamanın açılış kontrolü migration sonrası şemayı kabul etmeli.
        engine = create_engine(f"sqlite:///{path}")
        initialize(engine)
        engine.dispose()
    finally:
        engine.dispose()


def test_migrate_is_idempotent(tmp_path):
    path = tmp_path / "fresh.db"
    engine = create_engine(f"sqlite:///{path}")
    module = load(MIGRATE)
    first = module.migrate(engine)
    second = module.migrate(engine)
    assert first[0] and second == ([], [])
    initialize(engine)
    engine.dispose()


def test_migrate_keeps_existing_full_schema(tmp_path):
    path = tmp_path / "full.db"
    engine = create_engine(f"sqlite:///{path}")
    Base.metadata.create_all(engine)
    created, added = load(MIGRATE).migrate(engine)
    assert (created, added) == ([], [])
    engine.dispose()
