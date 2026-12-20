"""Mevcut SQLite veritabanını güncel ORM şemasına getirir. Eklemelidir.

Var olan tablo ve veriler korunur; yalnızca eksik tablolar ve eksik sütunlar
eklenir. Hiçbir tablo, sütun veya satır silinmez veya yeniden oluşturulmaz.
Sonunda app.db.initialize() ile şemanın uyumlu olduğu doğrulanır.
"""

from dotenv import load_dotenv

load_dotenv()

from sqlalchemy import inspect, text

from app.db import Base, engine, initialize
from app import operations  # noqa: F401  (tüm modelleri metadata'ya kaydeder)
from app.api import geo  # noqa: F401

# Eski SQLite veritabanlarında sonradan eklenen sütunlar. ADD COLUMN kısıtları
# sınırlı desteklediği için NOT NULL sütunlar varsayılan değerle eklenir.
ADDED_COLUMNS = {
    "reports": [
        ("disaster_id", "INTEGER REFERENCES disasters(id) ON DELETE SET NULL"),
    ],
    "disasters": [
        ("created_at", "DATETIME"),
    ],
}


def migrate(target):
    inspector = inspect(target)
    existing = set(inspector.get_table_names())
    Base.metadata.create_all(target)
    created = sorted(set(inspect(target).get_table_names()) - existing)
    added = []
    with target.begin() as conn:
        for table, columns in ADDED_COLUMNS.items():
            if table not in existing:
                continue
            present = {c["name"] for c in inspect(conn).get_columns(table)}
            for name, ddl in columns:
                if name not in present:
                    conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {name} {ddl}"))
                    added.append(f"{table}.{name}")
        # Eski disasters satırlarında created_at NULL kalırsa API şema doğrulaması (500)
        # başarısız olur; mevcut kayıtları silmeden UTC zaman damgasıyla doldur.
        if "disasters" in existing:
            conn.execute(
                text(
                    "UPDATE disasters SET created_at = CURRENT_TIMESTAMP "
                    "WHERE created_at IS NULL"
                )
            )
    return created, added


if __name__ == "__main__":
    if engine.dialect.name != "sqlite":
        raise SystemExit(
            "SQLite dışındaki veritabanları için ekip migration hazırlamalıdır. "
            "SQL Server şeması database/schema_mssql.sql dosyasındadır."
        )
    before = set(inspect(engine).get_table_names())
    created, added = migrate(engine)
    after = set(inspect(engine).get_table_names())
    missing = {t.name for t in Base.metadata.sorted_tables} - after
    if missing:
        raise SystemExit("Eksik tablolar: " + ", ".join(sorted(missing)))
    # Uygulamanın açılış kontrolüyle aynı doğrulama.
    initialize(engine)
    print(
        f"SQLite şeması hazır. Önce {len(before)}, sonra {len(after)} tablo. "
        f"Yeni tablolar: {', '.join(created) or 'yok'}. "
        f"Eklenen sütunlar: {', '.join(added) or 'yok'}."
    )
