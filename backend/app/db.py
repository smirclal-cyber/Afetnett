import os
import sqlite3
from datetime import datetime, timezone

from sqlalchemy import (
    create_engine,
    DateTime,
    ForeignKey,
    String,
    UnicodeText,
    Unicode,
    inspect,
    event,
)
from sqlalchemy.engine import Engine, make_url
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

URL = os.getenv("DATABASE_URL", "sqlite:///./afetnet_mert_v2.db")
url = make_url(URL)
sqlite = url.get_backend_name() == "sqlite"
# MSSQL: ODBC bağlantısında sürücü adı ve Windows kimlik doğrulaması URL'den gelir.
# Sürücü belirtilmemişse ODBC Driver 18 kullanılır; parola yalnızca ortam değişkeninden okunur.
if not sqlite:
    query = dict(url.query)
    query.setdefault("driver", "ODBC Driver 18 for SQL Server")
    query.setdefault("TrustServerCertificate", "yes")
    url = url.set(query=query)

engine_kwargs = {
    "connect_args": {"check_same_thread": False} if sqlite else {},
    # SQL Server Express bağlantıları boşta düşebilir; her kullanımdan önce doğrula.
    "pool_pre_ping": True,
}
if not sqlite:
    engine_kwargs["pool_size"] = int(os.getenv("DB_POOL_SIZE", "5"))
    engine_kwargs["max_overflow"] = int(os.getenv("DB_MAX_OVERFLOW", "10"))
    engine_kwargs["pool_timeout"] = int(os.getenv("DB_POOL_TIMEOUT", "30"))

engine = create_engine(url, **engine_kwargs)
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
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False
    )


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


@event.listens_for(Engine, "connect")
def use_fk(conn, record):
    if isinstance(conn, sqlite3.Connection):
        conn.execute("PRAGMA foreign_keys=ON")


def connect(target=engine):
    """Bağlantıyı açılışta doğrular; hata mesajı gizli bilgi içermez."""
    try:
        with target.connect():
            pass
    except Exception as error:
        backend = target.url.get_backend_name()
        hint = (
            "SQL Server erişilemiyor. .\\SQLEXPRESS çalışıyor mu, ODBC Driver 18 kurulu mu, "
            "DATABASE_URL doğru mu ve Windows kimlik doğrulaması (Trusted_Connection) için "
            "kullanıcı veritabanına yetkili mi kontrol edin."
            if backend == "mssql"
            else f"Veritabanına bağlanılamadı ({backend}). DATABASE_URL değerini kontrol edin."
        )
        raise RuntimeError(
            f"{hint} Ayrıntı: {type(error).__name__}"
        ) from error


def initialize(target):
    """Modelleri kaydeder, bağlantıyı ve mevcut şemayı doğrular."""
    from app import operations
    from app.api import geo

    connect(target)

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
