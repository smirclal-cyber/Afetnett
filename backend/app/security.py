import os
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from dotenv import load_dotenv
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.db import User, get_db

# Anahtar yalnızca ortamdan gelir. Depoda veya kaynak kodda gizli değer tutulmaz.
load_dotenv()
secret = os.getenv("JWT_SECRET", "")
if len(secret) < 32:
    raise RuntimeError(
        "JWT_SECRET ortam değişkeni gerekli ve en az 32 karakter olmalı. "
        ".env.example dosyasını .env olarak kopyalayıp kendi anahtarınızı girin."
    )
ph = PasswordHasher()
bearer = HTTPBearer(auto_error=False)


def hash_password(p):
    return ph.hash(p)


def verify_password(p, h):
    try:
        return ph.verify(h, p)
    except (VerificationError, InvalidHashError):
        return False


def token(user):
    now = datetime.now(timezone.utc)
    return jwt.encode(
        {
            "sub": str(user.id),
            "iat": now,
            "exp": now + timedelta(minutes=30),
            "iss": "afetnet",
            "aud": "afetnet-api",
        },
        secret,
        algorithm="HS256",
    )


def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
):
    try:
        if not credentials:
            raise ValueError()
        data = jwt.decode(
            credentials.credentials,
            secret,
            algorithms=["HS256"],
            issuer="afetnet",
            audience="afetnet-api",
            options={"require": ["sub", "exp", "iat"]},
        )
        user = db.get(User, int(data["sub"]))
        if not user:
            raise ValueError()
        return user
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise HTTPException(
            401, "Gecersiz oturum", headers={"WWW-Authenticate": "Bearer"}
        )


def roles(*allowed):
    def check(user: User = Depends(current_user)):
        if user.role not in allowed:
            raise HTTPException(403, "Yetkisiz islem")
        return user

    return check
