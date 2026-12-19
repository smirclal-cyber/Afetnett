"""Stok işlemleri tek bir SQLAlchemy oturumunda yürütülür. İşlemi API katmanı onaylar."""

from sqlalchemy import select
from sqlalchemy.orm import Session
from .operations import Warehouse, Product, Stock, Movement, Aid


class Conflict(ValueError):
    pass


def ensure(db: Session, model, **identity):
    row = db.scalar(select(model).filter_by(**identity))
    if row is None:
        row = model(**identity)
        db.add(row)
        db.flush()
    return row


def balance(db, warehouse_id, product_id, create=False):
    identity = dict(warehouse_id=warehouse_id, product_id=product_id)
    if create:
        return ensure(db, Stock, **identity)
    stock = db.scalar(select(Stock).filter_by(**identity))
    if stock is None:
        raise Conflict("Bu depoda ürün bulunmuyor")
    return stock


def change(db, stock, delta, kind, actor_id, reference, aid=None):
    if type(delta) is not int or delta == 0:
        raise Conflict("Miktar sıfırdan farklı bir tam sayı olmalı")
    if not (0 <= stock.quantity + delta <= 2_000_000_000):
        raise Conflict("Stok yetersiz veya miktar sınırı aşıldı")
    if db.scalar(select(Movement.id).filter_by(reference=reference)) is not None:
        raise Conflict("İşlem referansı daha önce kullanılmış")
    if kind == "yardim":
        if (
            aid is None
            or aid.status != "onaylandi"
            or aid.product_id != stock.product_id
            or aid.quantity != -delta
        ):
            raise Conflict("Ürün, miktar veya talep durumu uyuşmuyor")
        aid.status = "karsilandi"
    entry = Movement(
        stock_id=stock.id,
        actor_id=actor_id,
        aid_id=aid.id if aid else None,
        kind=kind,
        delta=delta,
        before_qty=stock.quantity,
        after_qty=stock.quantity + delta,
        reference=reference,
    )
    stock.quantity = entry.after_qty
    db.add(entry)
    # Hem stok hem de talep sürüm kontrollü. Çakışma tüm hareketi geri alır.
    db.flush()
    return entry


def fulfill(db, aid: Aid, warehouse_id: int, actor_id: int):
    if aid.status != "onaylandi":
        raise Conflict("Yalnızca onaylı talep karşılanabilir")
    stock = balance(db, warehouse_id, aid.product_id)
    return change(
        db, stock, -aid.quantity, "yardim", actor_id, "aid:" + str(aid.id), aid
    )


def levels(db, critical=False):
    q = (
        select(
            Stock.id,
            Stock.warehouse_id,
            Stock.product_id,
            Warehouse.name.label("warehouse"),
            Product.name.label("item"),
            Product.unit,
            Stock.quantity,
            Stock.threshold,
            Stock.version,
        )
        .select_from(Stock)
        .join(Warehouse, Stock.warehouse_id == Warehouse.id)
        .join(Product, Stock.product_id == Product.id)
    )
    if critical:
        q = q.where(Stock.quantity <= Stock.threshold)
    return [
        dict(row)
        for row in db.execute(
            q.order_by(Stock.quantity - Stock.threshold, Stock.id)
        ).mappings()
    ]
