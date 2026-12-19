import os
from sqlalchemy import create_engine, String, ForeignKey, UnicodeText, Unicode, inspect
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

URL = os.getenv("DATABASE_URL", "sqlite:///./afetnet_mert_v2.db")
engine = create_engine(
    URL,
    connect_args={"check_same_thread": False} if URL.startswith("sqlite") else {},
    pool_pre_ping=True,
)
Session = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True, index=True)
    name: Mapped[str] = mapped_column(Unicode(120))
    password_hash: Mapped[str] = mapped_column(String(512))
    role: Mapped[str] = mapped_column(String(32), default="ekip_uyesi")


class Disaster(Base):
    __tablename__ = "disasters"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(Unicode(160))
    description: Mapped[str] = mapped_column(UnicodeText)
    location: Mapped[str] = mapped_column(Unicode(250))


class Report(Base):
    __tablename__ = "reports"
    id: Mapped[int] = mapped_column(primary_key=True)
    description: Mapped[str] = mapped_column(UnicodeText)
    location: Mapped[str] = mapped_column(Unicode(250))
    status: Mapped[str] = mapped_column(String(32), default="bekliyor")
    disaster_id: Mapped[int | None] = mapped_column(
        ForeignKey("disasters.id", ondelete="SET NULL"), nullable=True
    )
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))


def get_db():
    with Session() as db:
        yield db


import sqlite3
from sqlalchemy import event
from sqlalchemy.engine import Engine


@event.listens_for(Engine, "connect")
def use_fk(conn, record):
    if isinstance(conn, sqlite3.Connection):
        conn.execute("PRAGMA foreign_keys=ON")


def initialize(target):
    # Mert'in v1 ve API'nin eski şemalarını sessizce değiştirmeyin.
    from app import operations
    from app.api import geo

    inspector = inspect(target)
    tables = set(inspector.get_table_names())
    if tables:
        for table in Base.metadata.sorted_tables:
            if table.name not in tables or set(table.c.keys()) != {
                col["name"] for col in inspector.get_columns(table.name)
            }:
                raise RuntimeError(
                    f"Şema farklı ({table.name}). Yeni bir test veritabanı seçin."
                )
        return
    Base.metadata.create_all(target)
