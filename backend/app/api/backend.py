from typing import Literal, Annotated
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.db import User, Disaster, Report, get_db
from app.security import hash_password, verify_password, token, current_user, roles

router = APIRouter()
staff = roles("admin", "yonetici", "operator")
managers = roles("admin", "yonetici")
Short = Annotated[str, Field(min_length=1, max_length=250)]
Long = Annotated[str, Field(min_length=1, max_length=5000)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Register(Input):
    email: EmailStr
    name: Annotated[str, Field(min_length=1, max_length=120)]
    password: Annotated[str, Field(min_length=12, max_length=128)]


class Login(Input):
    email: EmailStr
    password: Annotated[str, Field(min_length=1, max_length=128)]


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    name: str
    role: str


class DisasterIn(Input):
    title: Annotated[str, Field(min_length=1, max_length=160)]
    description: Long
    location: Short


class DisasterOut(DisasterIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class ReportIn(Input):
    description: Long
    location: Short
    disaster_id: int | None = None


class ReportOut(ReportIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: str
    user_id: int


class Status(Input):
    status: Literal["bekliyor", "inceleniyor", "onaylandi", "reddedildi"]


def get_or_404(db, model, id):
    obj = db.get(model, id)
    if obj is None:
        raise HTTPException(404, "Kayit bulunamadi")
    return obj


@router.post("/auth/register", response_model=UserOut, status_code=201)
def register(body: Register, db: Session = Depends(get_db)):
    user = User(
        email=body.email.lower(),
        name=body.name,
        password_hash=hash_password(body.password),
        role="ekip_uyesi",
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "E-posta zaten kayitli")
    return user


@router.post("/auth/login")
def login(body: Login, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == body.email.lower()))
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(401, "Gecersiz kimlik bilgileri")
    return {"access_token": token(user), "token_type": "bearer"}


@router.get("/auth/me", response_model=UserOut)
def me(user: User = Depends(current_user)):
    return user


@router.post("/disasters", response_model=DisasterOut, status_code=201)
def create_disaster(
    body: DisasterIn, db: Session = Depends(get_db), user: User = Depends(staff)
):
    obj = Disaster(**body.model_dump())
    db.add(obj)
    db.commit()
    return obj


@router.get("/disasters", response_model=list[DisasterOut])
def list_disasters(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return db.scalars(select(Disaster).order_by(Disaster.id)).all()


@router.put("/disasters/{id}", response_model=DisasterOut)
def update_disaster(
    id: int,
    body: DisasterIn,
    db: Session = Depends(get_db),
    user: User = Depends(staff),
):
    obj = get_or_404(db, Disaster, id)
    for k, v in body.model_dump().items():
        setattr(obj, k, v)
    db.commit()
    return obj


@router.delete("/disasters/{id}", status_code=204)
def delete_disaster(
    id: int, db: Session = Depends(get_db), user: User = Depends(managers)
):
    obj = get_or_404(db, Disaster, id)
    for report in db.scalars(select(Report).where(Report.disaster_id == id)):
        report.disaster_id = None
    db.delete(obj)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Bağlı kayıtlar var")
    return Response(status_code=204)


@router.post("/reports", response_model=ReportOut, status_code=201)
def create_report(
    body: ReportIn, db: Session = Depends(get_db), user: User = Depends(current_user)
):
    if body.disaster_id is not None:
        get_or_404(db, Disaster, body.disaster_id)
    obj = Report(**body.model_dump(), user_id=user.id, status="bekliyor")
    db.add(obj)
    db.commit()
    return obj


@router.get("/reports", response_model=list[ReportOut])
def list_reports(db: Session = Depends(get_db), user: User = Depends(current_user)):
    q = select(Report).order_by(Report.id)
    if user.role == "ekip_uyesi":
        q = q.where(Report.user_id == user.id)
    return db.scalars(q).all()


@router.patch("/reports/{id}/status", response_model=ReportOut)
def update_status(
    id: int, body: Status, db: Session = Depends(get_db), user: User = Depends(staff)
):
    obj = get_or_404(db, Report, id)
    obj.status = body.status
    db.commit()
    return obj


class RoleUpdate(Input):
    role: Literal["admin", "yonetici", "operator", "ekip_uyesi"]


@router.get("/users", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db), user: User = Depends(managers)):
    return db.scalars(select(User).order_by(User.id)).all()


@router.patch("/users/{id}/role", response_model=UserOut)
def update_role(
    id: int,
    body: RoleUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(roles("admin")),
):
    if id == user.id:
        raise HTTPException(400, "Kendi rolunuzu degistiremezsiniz")
    from app.operations import Member

    target = get_or_404(db, User, id)
    if (
        body.role != "ekip_uyesi"
        and db.scalar(select(Member.team_id).filter_by(user_id=id).limit(1)) is not None
    ):
        raise HTTPException(
            409, "Rol değiştirmeden önce kullanıcıyı ekiplerden çıkarın"
        )
    target.role = body.role
    db.commit()
    return target
