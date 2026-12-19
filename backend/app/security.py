import os, secrets
from datetime import datetime, timedelta, timezone
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.db import User,get_db
secret=os.getenv('JWT_SECRET') or secrets.token_urlsafe(48)
if os.getenv('APP_ENV')=='production' and len(os.getenv('JWT_SECRET',''))<32: raise RuntimeError('JWT_SECRET required')
ph=PasswordHasher(); bearer=HTTPBearer(auto_error=False)
def hash_password(p): return ph.hash(p)
def verify_password(p,h):
    try: return ph.verify(h,p)
    except (VerificationError,InvalidHashError): return False
def token(user):
    now=datetime.now(timezone.utc)
    return jwt.encode({'sub':str(user.id),'iat':now,'exp':now+timedelta(minutes=30),'iss':'afetnet','aud':'afetnet-api'},secret,algorithm='HS256')
def current_user(credentials: HTTPAuthorizationCredentials|None=Depends(bearer),db:Session=Depends(get_db)):
    try:
        if not credentials: raise ValueError()
        data=jwt.decode(credentials.credentials,secret,algorithms=['HS256'],issuer='afetnet',audience='afetnet-api',options={'require':['sub','exp','iat']})
        user=db.get(User,int(data['sub']))
        if not user: raise ValueError()
        return user
    except (jwt.InvalidTokenError,ValueError,TypeError): raise HTTPException(401,'Gecersiz oturum',headers={'WWW-Authenticate':'Bearer'})
def roles(*allowed):
    def check(user:User=Depends(current_user)):
        if user.role not in allowed: raise HTTPException(403,'Yetkisiz islem')
        return user
    return check
