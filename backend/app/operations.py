"""AFETNET ortak şeması. Veritabanı tarihleri UTC olarak saklanır."""

from datetime import datetime, timezone

from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Index,
    text,
    event,
    Integer,
    Unicode,
    UniqueConstraint,
)

from app.db import Base


def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def pk():
    return Column(Integer, primary_key=True)


def fk(target, optional=False):
    return Column(Integer, ForeignKey(target + ".id"), nullable=optional, index=True)


def label(size=120):
    return Column(Unicode(size), nullable=False)


def timestamp():
    return Column(DateTime, default=now, nullable=False)


class Priority(Base):
    __tablename__ = "priorities"
    __table_args__ = (
        CheckConstraint("score BETWEEN 0 AND 100", name="ck_priority_score"),
        # AFETT-39: priorities.level yalnızca dusuk/orta/yuksek alır. 'kritik' bu
        # tabloda kullanılamaz; aid_requests.priority'nin 'kritik' değeriyle aynı
        # olmamalıdır (iki alan farklı işlevdedir).
        CheckConstraint(
            "(score < 50 AND level='dusuk') OR (score BETWEEN 50 AND 74 AND level='orta') OR (score >= 75 AND level='yuksek')",
            name="ck_priority_band",
        ),
        Index("ix_priority_event_id", "disaster_id", "id"),
    )
    id = pk()
    disaster_id = fk("disasters")
    author_id = fk("users")
    factors = label(500)
    score = Column(Integer, nullable=False)
    level = label(20)
    created_at = timestamp()


class Team(Base):
    __tablename__ = "teams"
    __table_args__ = (
        CheckConstraint(
            "ltrim(rtrim(name)) <> '' AND ltrim(rtrim(specialty)) <> ''",
            name="ck_team_names",
        ),
    )
    version = Column(Integer, nullable=False)
    __mapper_args__ = {"version_id_col": version}
    id = pk()
    name = Column(Unicode(120), unique=True, nullable=False)
    specialty = label()
    disaster_id = fk("disasters", True)


class Member(Base):
    __tablename__ = "team_members"
    joined_at = timestamp()
    team_id = Column(ForeignKey("teams.id"), primary_key=True)
    user_id = Column(ForeignKey("users.id"), primary_key=True)


class Task(Base):
    __tablename__ = "tasks"
    __table_args__ = (
        CheckConstraint(
            "status IN ('atandi','devam_ediyor','tamamlandi','iptal')",
            name="ck_task_state",
        ),
        CheckConstraint(
            "(status='atandi' AND started_at IS NULL AND finished_at IS NULL) OR (status='devam_ediyor' AND started_at IS NOT NULL AND finished_at IS NULL) OR (status='tamamlandi' AND started_at IS NOT NULL AND finished_at IS NOT NULL) OR (status='iptal' AND finished_at IS NOT NULL)",
            name="ck_task_times",
        ),
        CheckConstraint(
            "finished_at IS NULL OR started_at IS NULL OR finished_at >= started_at",
            name="ck_task_order",
        ),
        Index("ix_team_state", "team_id", "status"),
    )
    id = pk()
    title = label()
    disaster_id = fk("disasters")
    team_id = fk("teams")
    assignee_id = fk("users", True)
    status = label(32)
    created_at = timestamp()
    started_at = Column(DateTime)
    finished_at = Column(DateTime)
    version = Column(Integer, nullable=False)
    __mapper_args__ = {"version_id_col": version}


class History(Base):
    __tablename__ = "task_history"
    id = pk()
    task_id = fk("tasks")
    actor_id = fk("users")
    status = label(32)
    created_at = timestamp()


class Aid(Base):
    __tablename__ = "aid_requests"
    __table_args__ = (
        CheckConstraint("quantity BETWEEN 1 AND 2000000000", name="ck_aid_amount"),
        # AFETT-39: aid_requests.priority yardım talebi aciliyeti; 'kritik' değerini
        # kabul eder. Bu, priorities.level (yalnızca dusuk/orta/yuksek) ile farklı
        # bir sistemdir; isim benzerliği olsa da bağımsız alanlardır.
        CheckConstraint(
            "priority IN ('dusuk','orta','yuksek','kritik')", name="ck_aid_priority"
        ),
        CheckConstraint(
            "status IN ('bekliyor','onaylandi','reddedildi','karsilandi')",
            name="ck_aid_status",
        ),
    )
    product_id = fk("products")
    id = pk()
    disaster_id = fk("disasters")
    user_id = fk("users")
    item = label()
    quantity = Column(Integer, nullable=False)
    unit = label()
    priority = label(20)
    status = label(32)
    created_at = timestamp()
    version = Column(Integer, nullable=False)
    __mapper_args__ = {"version_id_col": version}


class Warehouse(Base):
    __tablename__ = "warehouses"
    id = pk()
    name = Column(Unicode(120), nullable=False, unique=True)


class Product(Base):
    __tablename__ = "products"
    __table_args__ = (UniqueConstraint("name", "unit", name="uq_product_unit"),)
    id = pk()
    name = label()
    unit = label()


class Stock(Base):
    __tablename__ = "stock_levels"
    __table_args__ = (
        UniqueConstraint("warehouse_id", "product_id", name="uq_balance"),
        CheckConstraint(
            "quantity BETWEEN 0 AND 2000000000 AND threshold BETWEEN 0 AND 2000000000",
            name="ck_balance",
        ),
    )
    id = pk()
    warehouse_id = fk("warehouses")
    product_id = fk("products")
    quantity = Column(Integer, nullable=False, default=0)
    threshold = Column(Integer, nullable=False, default=0)
    version = Column(Integer, nullable=False)
    __mapper_args__ = {"version_id_col": version}


class Movement(Base):
    __tablename__ = "stock_movements"
    __table_args__ = (
        CheckConstraint(
            "before_qty BETWEEN 0 AND 2000000000 AND after_qty BETWEEN 0 AND 2000000000 AND delta<>0 AND after_qty-before_qty=delta",
            name="ck_stock_arithmetic",
        ),
        CheckConstraint(
            "(kind='giris' AND delta>0) OR (kind='cikis' AND delta<0) OR kind='sayim' OR (kind='yardim' AND delta<0)",
            name="ck_stock_direction",
        ),
        CheckConstraint(
            "(aid_id IS NULL AND kind<>'yardim') OR (aid_id IS NOT NULL AND kind='yardim')",
            name="ck_stock_aid",
        ),
        # SQL Server normal UNIQUE dizininde tek bir NULL kabul eder.
        Index(
            "uq_fulfilled_aid",
            "aid_id",
            unique=True,
            sqlite_where=text("aid_id IS NOT NULL"),
            mssql_where=text("aid_id IS NOT NULL"),
        ),
        Index("ix_stock_ledger", "stock_id", "id"),
    )
    id = pk()
    stock_id = fk("stock_levels")
    actor_id = fk("users")
    aid_id = fk("aid_requests", True)
    reference = Column(Unicode(100), nullable=False, unique=True)
    kind = label(20)
    delta = Column(Integer, nullable=False)
    before_qty = Column(Integer, nullable=False)
    after_qty = Column(Integer, nullable=False)
    created_at = timestamp()


@event.listens_for(Movement, "before_update")
@event.listens_for(Movement, "before_delete")
def preserve_history(mapper, connection, target):
    raise ValueError("Stok hareketi değiştirilemez. Düzeltme hareketi girin.")
