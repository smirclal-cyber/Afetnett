from contextlib import contextmanager
from typing import Annotated, Literal
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Query
from pydantic import Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm.exc import StaleDataError

from app.api.backend import Input, get_or_404
from app.api.coordination import Actor, DB, Id, Manager, Name, Staff
from app.db import Disaster
from app.operations import Aid, Warehouse, Product, Movement
from app.inventory import balance, change, ensure, fulfill, levels, Conflict
from app.scoring import Count

router = APIRouter(tags=["Yardım ve stok"])
Amount = Annotated[int, Field(strict=True, gt=0, le=2_000_000_000)]


@contextmanager
def transaction(db):
    try:
        yield
        db.commit()
    except Conflict as exc:
        db.rollback()
        raise HTTPException(409, str(exc)) from exc
    except (StaleDataError, IntegrityError) as exc:
        db.rollback()
        raise HTTPException(
            409, "Kayıt çakıştı. Güncel miktar ve işlem geçmişini kontrol edin."
        ) from exc
    except Exception:
        db.rollback()
        raise


class RequestIn(Input):
    disaster_id: Id
    item: Name
    unit: Name
    quantity: Amount
    # AFETT-39: bu alan yardım talebinin kendi aciliyet önceliğidir ve 'kritik' değerini
    # kabul eder. Bu, operations.py'deki priorities.level (yalnızca dusuk/orta/yuksek)
    # ile farklı bir sistemdir; iki alanı karıştırmamak için belgelendi.
    priority: Literal["dusuk", "orta", "yuksek", "kritik"]


@router.post("/aid-requests", status_code=201)
def request_aid(body: RequestIn, db: DB, user: Actor):
    with transaction(db):
        get_or_404(db, Disaster, body.disaster_id)
        product = ensure(db, Product, name=body.item, unit=body.unit)
        row = Aid(
            **body.model_dump(),
            product_id=product.id,
            user_id=user.id,
            status="bekliyor",
        )
        db.add(row)
    db.refresh(row)
    return row


@router.get("/aid-requests")
def requests(db: DB, user: Actor):
    q = select(Aid).order_by(Aid.id)
    if user.role == "ekip_uyesi":
        q = q.where(Aid.user_id == user.id)
    return db.scalars(q).all()


class Decision(Input):
    status: Literal["onaylandi", "reddedildi", "karsilandi"]
    warehouse_id: Id | None = None


@router.patch("/aid-requests/{id}/status")
def decide(id: int, body: Decision, db: DB, user: Staff):
    with transaction(db):
        row = get_or_404(db, Aid, id)
        if body.status == "karsilandi":
            if row.status != "onaylandi":
                raise Conflict("Önce talebi onaylayın")
            if not body.warehouse_id:
                raise HTTPException(422, "Karşılama için warehouse_id zorunludur")
            get_or_404(db, Warehouse, body.warehouse_id)
            fulfill(db, row, body.warehouse_id, user.id)
        else:
            if body.warehouse_id is not None:
                raise HTTPException(422, "Depo sadece karşılama adımında seçilir")
            if row.status != "bekliyor":
                raise Conflict("Geçersiz durum geçişi")
            row.status = body.status
    db.refresh(row)
    return row


class WarehouseIn(Input):
    name: Name


class ProductIn(WarehouseIn):
    unit: Name


def register(db, model, body):
    with transaction(db):
        row = model(**body.model_dump())
        db.add(row)
    db.refresh(row)
    return row


@router.post("/warehouses", status_code=201)
def warehouse(body: WarehouseIn, db: DB, user: Manager):
    return register(db, Warehouse, body)


@router.get("/warehouses")
def warehouses(db: DB, user: Staff):
    return db.scalars(select(Warehouse).order_by(Warehouse.id)).all()


@router.post("/products", status_code=201)
def product(body: ProductIn, db: DB, user: Manager):
    return register(db, Product, body)


@router.get("/products")
def products(db: DB, user: Staff):
    return db.scalars(select(Product).order_by(Product.id)).all()


class Snapshot(Input):
    warehouse: Name
    item: Name
    unit: Name = "adet"
    quantity: Count
    threshold: Count
    expected_version: Id | None = None


@router.put("/stock/levels")
def update_level(body: Snapshot, db: DB, user: Manager):
    """Mutlak sayım değeri. Miktar değişirse farkı da hareket olarak kaydet."""
    with transaction(db):
        warehouse = ensure(db, Warehouse, name=body.warehouse)
        product = ensure(db, Product, name=body.item, unit=body.unit)
        row = balance(db, warehouse.id, product.id, True)
        if body.expected_version is not None and row.version != body.expected_version:
            raise Conflict("Sayım sırasında stok değişti")
        row.threshold = body.threshold
        if row.quantity != body.quantity:
            change(
                db,
                row,
                body.quantity - row.quantity,
                "sayim",
                user.id,
                "count:" + uuid4().hex,
            )
    return dict(
        id=row.id,
        critical=row.quantity <= row.threshold,
        warehouse_id=row.warehouse_id,
        product_id=row.product_id,
        version=row.version,
        quantity=row.quantity,
    )


@router.get("/stock/levels")
def stock_levels(db: DB, user: Staff):
    return levels(db)


@router.get("/stock/alerts")
def alerts(db: DB, user: Staff):
    return levels(db, critical=True)


class Transfer(Input):
    warehouse_id: Id
    product_id: Id
    kind: Literal["giris", "cikis"]
    quantity: Amount
    reference: Annotated[
        str, Field(min_length=1, max_length=80, pattern=r"^[a-zA-Z0-9_-]+$")
    ]


@router.post("/stock/movements", status_code=201)
def transfer(body: Transfer, db: DB, user: Staff):
    with transaction(db):
        get_or_404(db, Warehouse, body.warehouse_id)
        get_or_404(db, Product, body.product_id)
        inbound = body.kind == "giris"
        row = balance(db, body.warehouse_id, body.product_id, inbound)
        movement = change(
            db,
            row,
            body.quantity if inbound else -body.quantity,
            body.kind,
            user.id,
            body.reference,
        )
    db.refresh(movement)
    return movement


@router.get("/stock/movements")
def ledger(
    db: DB,
    user: Staff,
    warehouse_id: int | None = None,
    product_id: int | None = None,
    aid_id: int | None = None,
    before: int | None = None,
    limit: int = Query(100, ge=1, le=500),
):
    from app.operations import Stock

    q = (
        select(
            Movement,
            Stock.warehouse_id,
            Stock.product_id,
            Product.name,
            Product.unit,
            Warehouse.name,
        )
        .select_from(Movement)
        .join(Stock, Movement.stock_id == Stock.id)
        .join(Product, Product.id == Stock.product_id)
        .join(Warehouse, Warehouse.id == Stock.warehouse_id)
    )
    if warehouse_id is not None:
        q = q.where(Stock.warehouse_id == warehouse_id)
    if product_id is not None:
        q = q.where(Stock.product_id == product_id)
    if aid_id is not None:
        q = q.where(Movement.aid_id == aid_id)
    if before is not None:
        q = q.where(Movement.id < before)
    return [
        {
            **{col.name: getattr(m, col.name) for col in Movement.__table__.columns},
            "warehouse_id": wid,
            "product_id": pid,
            "item": name,
            "unit": unit,
            "warehouse": wh,
        }
        for m, wid, pid, name, unit, wh in db.execute(
            q.order_by(Movement.id.desc()).limit(limit)
        )
    ]
