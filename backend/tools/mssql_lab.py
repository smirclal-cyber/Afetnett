"""SQL Server 2019+ üzerinde ayrı test veritabanları ile isteğe bağlı uçtan uca kontrol."""

import argparse
from uuid import uuid4

from sqlalchemy import URL, create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool
from app.inventory import change
from app.operations import Stock
from tools.demo import seed, snapshot


def connect(server, database):
    url = URL.create(
        "mssql+pyodbc",
        host=server,
        database=database,
        query={
            "driver": "ODBC Driver 18 for SQL Server",
            "Encrypt": "yes",
            "TrustServerCertificate": "no",
        },
    )
    return create_engine(url, poolclass=NullPool)


def batch(conn, sql, params=()):
    cursor = conn.cursor()
    try:
        cursor.execute(sql, *params)
        while cursor.nextset():
            pass
    finally:
        cursor.close()


def check(server):
    import pyodbc

    pyodbc.pooling = False
    name = "AFETNET_LAB_" + uuid4().hex
    restored = name + "_COPY"
    master = connect(server, "master")
    src = connect(server, name)
    dst = connect(server, restored)
    print("Kaynak", name, "Hedef", restored)
    try:
        with master.connect().execution_options(isolation_level="AUTOCOMMIT") as conn:
            raw = conn.connection.driver_connection
            roots = conn.exec_driver_sql("""
            SELECT CAST(SERVERPROPERTY('InstanceDefaultBackupPath') AS nvarchar(4000)),
                   CAST(SERVERPROPERTY('InstanceDefaultDataPath') AS nvarchar(4000)),
                   CAST(SERVERPROPERTY('InstanceDefaultLogPath') AS nvarchar(4000))
            """).one()
            if not all(roots):
                raise RuntimeError("SQL Server varsayılan klasörleri okunamadı")

            def join(root, filename):
                sep = "/" if "/" in root else chr(92)
                return root.rstrip(sep) + sep + filename

            bak = join(roots[0], name + ".bak")
            mdf = join(roots[1], restored + ".mdf")
            ldf = join(roots[2], restored + "_log.ldf")
            print("Sunucudaki yedek", bak)
            if conn.exec_driver_sql(
                "SELECT DB_ID(?),DB_ID(?)", (name, restored)
            ).one() != (None, None):
                raise RuntimeError("Test adı zaten var")
            batch(raw, f"CREATE DATABASE [{name}]")
            files = conn.exec_driver_sql(
                "SELECT type,name FROM sys.master_files WHERE database_id=DB_ID(?) ORDER BY type",
                (name,),
            ).all()
            if [f[0] for f in files] != [0, 1]:
                raise RuntimeError(
                    "Tek veri ve tek günlük dosyası olan bir test sunucusu gerekli"
                )
            seed(src)
            before = snapshot(src)
            with Session(src) as db:
                change(db, db.get(Stock, 1), 1, "giris", 1, "ROLLBACK")
                db.rollback()
            if before != (7, "karsilandi", [10, -3]) or snapshot(src) != before:
                raise RuntimeError("İşlem kontrolü başarısız")
            batch(
                raw,
                f"""DECLARE @bak nvarchar(4000)=?;
                BACKUP DATABASE [{name}] TO DISK=@bak WITH COPY_ONLY,CHECKSUM;
                RESTORE VERIFYONLY FROM DISK=@bak WITH FILE=1,CHECKSUM;""",
                (bak,),
            )
            with Session(src) as db, db.begin():
                change(db, db.get(Stock, 1), 5, "giris", 1, "TEST-02")
            if snapshot(src) != (12, "karsilandi", [10, -3, 5]):
                raise RuntimeError("Kaynak stok uyuşmuyor")

            # Üretilen adlar yalnızca harf, rakam ve alt çizgi içerir.
            # MOVE belirtimindeki dosya adları sunucu üst verisinden gelir.
            def literal(value):
                return "N'" + value.replace("'", "''") + "'"

            batch(
                raw,
                f"""
                IF DB_ID(N'{restored}') IS NOT NULL THROW 51000,'Hedef var',1;
                RESTORE DATABASE [{restored}] FROM DISK={literal(bak)}
                WITH FILE=1, CHECKSUM, RECOVERY,
                MOVE {literal(files[0][1])} TO {literal(mdf)},
                MOVE {literal(files[1][1])} TO {literal(ldf)};
                DBCC CHECKDB ([{restored}]) WITH NO_INFOMSGS,ALL_ERRORMSGS;
            """,
            )
            if snapshot(dst) != before:
                raise RuntimeError("Geri yüklenen veriler tutarsız")
            print(
                "MSSQL doğrulandı. Kaynak 12 litre, yedekten dönen 7 litre. İki hareket ve talep durumu eşleşti."
            )
    finally:
        for engine in (src, dst, master):
            engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server", required=True, help="SQL Server test örneğinin adı")
    parser.add_argument(
        "--create-lab",
        action="store_true",
        required=True,
        help="İki yeni test veritabanını ve yedeği oluşturur. Otomatik silmez.",
    )
    check(parser.parse_args().server)
