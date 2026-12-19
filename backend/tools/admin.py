"""Yeni yerel SQLite deneme veritabanında ilk yönetici hesabını oluşturur."""

from getpass import getpass
from sqlalchemy import select
from app.api.backend import Register
from app.db import Session, User, engine, initialize
from app.security import hash_password
from pydantic import ValidationError


def main():
    if engine.dialect.name != "sqlite" or engine.url.database != "./afetnet_mert_v2.db":
        raise SystemExit("Yalnızca varsayılan yerel deneme veritabanı desteklenir.")
    initialize(engine)
    with Session() as db, db.begin():
        if db.scalar(select(User.id).limit(1)) is not None:
            raise SystemExit("Kullanıcı kaydı var, işlem yapılmadı.")
        try:
            data = Register(
                name="Test Yöneticisi",
                email=input("E-posta > "),
                password=getpass("Parola (en az 12 karakter) > "),
            )
        except ValidationError:
            raise SystemExit("Geçersiz e-posta veya parola.") from None
        db.add(
            User(
                name=data.name,
                email=data.email.lower(),
                role="admin",
                password_hash=hash_password(data.password),
            )
        )
    print("Yerel test yöneticisi eklendi.")


if __name__ == "__main__":
    main()
