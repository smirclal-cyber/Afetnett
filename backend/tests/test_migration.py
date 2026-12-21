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
        assert added == ["reports.disaster_id", "disasters.created_at"]
        assert conn.execute("SELECT id,email,name,role FROM users").fetchall() == [
            (1, "eski@example.com", "Eski Kullanıcı", "admin")
        ]
        assert conn.execute("SELECT id,description,status,user_id,disaster_id FROM reports").fetchall() == [
            (1, "Eski ihbar", "bekliyor", 1, None)
        ]
        assert conn.execute("SELECT id,title,description,location FROM disasters").fetchall() == [(1, "Eski Sel", "kayıt", "Ankara")]
        conn.close()

        # Uygulamanın açılış kontrolü migration sonrası şemayı kabul etmeli.
        engine = create_engine(f"sqlite:///{path}")
        initialize(engine)
        engine.dispose()
    finally:
        engine.dispose()


def test_migrate_backfills_legacy_disaster_created_at(tmp_path):
    """Eski disasters satırları created_at NULL kalmamalı; API 500 üretmemeli."""
    path = tmp_path / "legacy_backfill.db"
    engine = legacy(path)
    try:
        load(MIGRATE).migrate(engine)
        with engine.connect() as c:
            val = c.execute(text("SELECT created_at FROM disasters WHERE id = 1")).scalar()
            assert val is not None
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


def test_migrate_keeps_legacy_priority_levels(tmp_path):
    """AFETT-39: migration eski öncelik kayıtlarını silmez veya yeniden sınıflamaz.

    Eski şemalı bir veritabanındaki 'kritik' değeri veritabanında kalır; yeni
    kayıtlar 50/75 sınırlarını kullanır. Kısıt değişikliği bilinçli olarak
    otomatik uygulanmaz (veri kaybı riski).
    """
    path = tmp_path / "legacy_priority.db"
    conn = sqlite3.connect(path)
    conn.executescript(
        """
        CREATE TABLE users (id INTEGER PRIMARY KEY, email VARCHAR(254) NOT NULL UNIQUE,
          name VARCHAR(120) NOT NULL, password_hash VARCHAR(512) NOT NULL, role VARCHAR(32) NOT NULL);
        CREATE TABLE disasters (id INTEGER PRIMARY KEY, title VARCHAR(160) NOT NULL,
          description TEXT NOT NULL, location VARCHAR(250) NOT NULL);
        CREATE TABLE priorities (id INTEGER PRIMARY KEY, disaster_id INTEGER NOT NULL,
          author_id INTEGER NOT NULL, factors VARCHAR(500) NOT NULL, score INTEGER NOT NULL,
          level VARCHAR(20) NOT NULL, created_at DATETIME NOT NULL,
          CONSTRAINT ck_priority_score CHECK (score BETWEEN 0 AND 100),
          CONSTRAINT ck_priority_band CHECK (
            (score < 25 AND level='dusuk') OR (score BETWEEN 25 AND 49 AND level='orta')
            OR (score BETWEEN 50 AND 74 AND level='yuksek') OR (score >= 75 AND level='kritik')));
        INSERT INTO users VALUES (1, 'eski@example.com', 'Eski', 'hash', 'admin');
        INSERT INTO disasters VALUES (1, 'Eski Sel', 'kayit', 'Ankara');
        INSERT INTO priorities VALUES (7, 1, 1, '{}', 90, 'kritik', '2026-01-01 00:00:00');
        """
    )
    conn.commit()
    conn.close()
    engine = create_engine(f"sqlite:///{path}")
    created, added = load(MIGRATE).migrate(engine)
    assert "priorities" not in created
    assert added == ["disasters.created_at"]
    with engine.connect() as c:
        assert c.execute(text("SELECT id, disaster_id, score, level FROM priorities")).all() == [
            (7, 1, 90, "kritik")
        ]
        assert c.execute(text("SELECT COUNT(*) FROM priorities")).scalar() == 1
    engine.dispose()


def test_migrate_preserves_priority_constraints_and_records(tmp_path):
    """AFETT-39: migration mevcut priority kayıtlarını ve kısıtları korur; veri silmez."""
    path = tmp_path / "priority_preserve.db"
    conn = sqlite3.connect(path)
    conn.executescript(
        """
        CREATE TABLE users (id INTEGER PRIMARY KEY, email VARCHAR(254) NOT NULL UNIQUE,
          name VARCHAR(120) NOT NULL, password_hash VARCHAR(512) NOT NULL, role VARCHAR(32) NOT NULL);
        CREATE TABLE disasters (id INTEGER PRIMARY KEY, title VARCHAR(160) NOT NULL,
          description TEXT NOT NULL, location VARCHAR(250) NOT NULL);
        CREATE TABLE priorities (id INTEGER PRIMARY KEY, disaster_id INTEGER NOT NULL,
          author_id INTEGER NOT NULL, factors VARCHAR(500) NOT NULL, score INTEGER NOT NULL,
          level VARCHAR(20) NOT NULL, created_at DATETIME NOT NULL,
          CONSTRAINT ck_priority_score CHECK (score BETWEEN 0 AND 100),
          CONSTRAINT ck_priority_band CHECK (
            (score < 50 AND level='dusuk') OR (score BETWEEN 50 AND 74 AND level='orta')
            OR (score BETWEEN 75 AND 100 AND level='yuksek')));
        INSERT INTO users VALUES (1, 'e@example.com', 'E', 'hash', 'admin');
        INSERT INTO disasters VALUES (1, 'Eski Sel', 'kayit', 'Ankara');
        INSERT INTO priorities VALUES (7, 1, 1, '{}', 90, 'yuksek', '2026-01-01 00:00:00');
        INSERT INTO priorities VALUES (8, 1, 1, '{}', 30, 'dusuk', '2026-01-02 00:00:00');
        """
    )
    conn.commit()
    conn.close()
    engine = create_engine(f"sqlite:///{path}")
    created, added = load(MIGRATE).migrate(engine)
    assert "priorities" not in created
    assert added == ["disasters.created_at"]
    with engine.connect() as c:
        rows = c.execute(text("SELECT id, score, level FROM priorities ORDER BY id")).all()
        assert rows == [(7, 90, "yuksek"), (8, 30, "dusuk")]
        assert c.execute(text("SELECT COUNT(*) FROM priorities")).scalar() == 2
    engine.dispose()
