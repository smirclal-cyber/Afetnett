from pathlib import Path
from sqlalchemy.dialects import mssql
from sqlalchemy.schema import CreateIndex, CreateTable
from app.db import Base
from app import operations  # noqa: F401
from app.api import geo  # noqa: F401


def ddl():
    dialect = mssql.dialect()
    dialect.deprecate_large_types = True
    lines = [
        "-- AFETNET | Mert Karakaya | Yalnızca boş test veritabanında çalıştırın.",
        "SET ANSI_NULLS ON;",
        "SET QUOTED_IDENTIFIER ON;",
        "SET ANSI_PADDING ON;",
        "SET ANSI_WARNINGS ON;",
        "SET CONCAT_NULL_YIELDS_NULL ON;",
        "SET ARITHABORT ON;",
        "SET NUMERIC_ROUNDABORT OFF;",
        "GO",
    ]
    for table in Base.metadata.sorted_tables:
        for query in [
            CreateTable(table),
            *(CreateIndex(i) for i in sorted(table.indexes, key=lambda i: i.name)),
        ]:
            lines.extend([str(query.compile(dialect=dialect)).strip() + ";", "GO"])
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    Path("schema_mssql.sql").write_text(ddl(), encoding="utf-8")
