"""Kişisel veri kullanmadan geçici bir yerel veritabanında stok ve geri yükleme testi."""

from tempfile import TemporaryDirectory
from pathlib import Path
from sqlalchemy import create_engine, select, URL
from sqlalchemy.orm import Session
from app.db import initialize, User, Disaster
from app.operations import Stock, Warehouse, Product, Aid, Movement
from app.inventory import change, balance, fulfill
from tools.backup import copy_checked


def database(path):
    return create_engine(URL.create("sqlite", database=str(path)))


def seed(engine):
    initialize(engine)
    with Session(engine) as db, db.begin():
        user = User(
            name="Deneme",
            email="test@example.invalid",
            role="operator",
            password_hash="disabled",
        )
        disaster = Disaster(
            title="Tatbikat", location="İzmir", description="Eğitim verisi"
        )
        wh = Warehouse(name="Merkez")
        item = Product(name="Su", unit="litre")
        db.add_all([user, disaster, wh, item])
        db.flush()
        row = balance(db, wh.id, item.id, True)
        change(db, row, 10, "giris", user.id, "TEST-01")
        aid = Aid(
            user_id=user.id,
            disaster_id=disaster.id,
            product_id=item.id,
            item=item.name,
            unit=item.unit,
            quantity=3,
            status="onaylandi",
            priority="orta",
        )
        db.add(aid)
        db.flush()
        fulfill(db, aid, wh.id, user.id)


def snapshot(engine):
    with Session(engine) as db:
        return (
            db.scalars(select(Stock.quantity)).one(),
            db.scalars(select(Aid.status)).one(),
            list(db.scalars(select(Movement.delta).order_by(Movement.id))),
        )


def run(folder):
    path = folder / "demo.db"
    engine = database(path)
    try:
        seed(engine)
        before = snapshot(engine)
        backup = copy_checked(path, folder / "backup.db")
        with Session(engine) as db, db.begin():
            change(db, db.scalars(select(Stock)).one(), 5, "giris", 1, "TEST-02")
        after = snapshot(engine)
    finally:
        engine.dispose()
    restored = database(copy_checked(backup, folder / "restored.db"))
    try:
        recovered = snapshot(restored)
    finally:
        restored.dispose()
    if (
        before != (7, "karsilandi", [10, -3])
        or after != (12, "karsilandi", [10, -3, 5])
        or recovered != before
    ):
        raise RuntimeError("Beklenen miktarlar veya hareketler uyuşmuyor")
    return before, after, recovered


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        for label, values in zip(
            ["Yedek anı", "Sonraki işlem", "Geri yüklenen"], run(Path(folder))
        ):
            print(f"{label} | {values[0]} litre | {values[1]} | {values[2]}")
        print("SQLite bütünlük, yabancı anahtar ve kayıt karşılaştırması başarılı.")
