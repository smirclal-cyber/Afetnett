from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.orm.exc import StaleDataError

from app.api.backend import Input, get_or_404, managers, staff
from app.db import Disaster, User, get_db
from app.operations import History, Member, Task, Team, now
from app.security import roles

router = APIRouter(tags=["Ekip ve görev"])
DB = Annotated[Session, Depends(get_db)]
Staff = Annotated[User, Depends(staff)]
Manager = Annotated[User, Depends(managers)]
Actor = Annotated[User, Depends(roles("admin", "yonetici", "operator", "ekip_uyesi"))]
Name = Annotated[str, Field(min_length=1, max_length=120)]
Id = Annotated[int, Field(gt=0, le=2147483647, strict=True)]
OPEN = ("atandi", "devam_ediyor")


def save(db, *items):
    db.add_all(items)
    try:
        db.commit()
    except (IntegrityError, StaleDataError) as exc:
        db.rollback()
        raise HTTPException(409, "Kayıt çakıştı. Veriyi yenileyin.") from exc


class TeamIn(Input):
    name: Name
    specialty: Name
    member_ids: list[Id] = Field(default_factory=list, max_length=200)


def team_info(db, t):
    return dict(
        id=t.id,
        name=t.name,
        specialty=t.specialty,
        disaster_id=t.disaster_id,
        available=t.disaster_id is None,
        member_ids=db.scalars(
            select(Member.user_id)
            .where(Member.team_id == t.id)
            .order_by(Member.user_id)
        ).all(),
    )


def idle(db, t):
    if db.scalar(
        select(Task.id).where(Task.team_id == t.id, Task.status.in_(OPEN)).limit(1)
    ):
        raise HTTPException(409, "Ekibin açık görevi var")


@router.post("/teams", status_code=201)
def create_team(body: TeamIn, db: DB, user: Manager):
    return store_team(body, db, None)


@router.put("/teams/{team_id}")
def write_team(body: TeamIn, db: DB, user: Manager, team_id: int):
    return store_team(body, db, team_id)


def store_team(body: TeamIn, db: DB, team_id: int | None):
    ids = set(body.member_ids)
    if len(ids) != len(body.member_ids) or len(ids) != db.scalar(
        select(func.count(User.id)).where(User.id.in_(ids), User.role == "ekip_uyesi")
    ):
        raise HTTPException(422, "Üye listesi geçersiz")
    if team_id is None:
        t = Team(name=body.name, specialty=body.specialty)
        db.add(t)
        try:
            db.flush()
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(409, "Ekip adı kullanılıyor") from exc
    else:
        t = get_or_404(db, Team, team_id)
        idle(db, t)
        existing = set(db.scalars(select(Member.user_id).filter_by(team_id=t.id)))
        for uid in existing - ids:
            db.delete(db.get(Member, (t.id, uid)))
        ids -= existing
        t.version += 1
        t.name, t.specialty = body.name, body.specialty
    save(db, t, *(Member(team_id=t.id, user_id=i) for i in ids))
    return team_info(db, t)


def member_teams(user):
    return select(Member.team_id).where(Member.user_id == user.id)


@router.get("/teams")
def teams(db: DB, user: Actor):
    q = select(Team).order_by(Team.id)
    if user.role == "ekip_uyesi":
        q = q.where(Team.id.in_(member_teams(user)))
    return [team_info(db, t) for t in db.scalars(q)]


class Assignment(Input):
    disaster_id: Id | None


@router.put("/teams/{team_id}/assignment")
def assign(team_id: int, body: Assignment, db: DB, user: Staff):
    t = get_or_404(db, Team, team_id)
    if body.disaster_id != t.disaster_id:
        idle(db, t)
        if body.disaster_id is not None:
            get_or_404(db, Disaster, body.disaster_id)
        t.disaster_id = body.disaster_id
        save(db, t)
    return team_info(db, t)


class TaskIn(Input):
    title: Name
    disaster_id: Id
    team_id: Id
    assignee_id: Id | None = None


@router.post("/tasks", status_code=201)
def create_task(body: TaskIn, db: DB, user: Staff):
    t = get_or_404(db, Team, body.team_id)
    if t.disaster_id != body.disaster_id:
        raise HTTPException(409, "Ekip bu afete atanmamış")
    if body.assignee_id and not db.get(Member, (t.id, body.assignee_id)):
        raise HTTPException(422, "Kullanıcı ekipte yok")
    t.version += 1
    task = Task(**body.model_dump(), status="atandi")
    db.add(task)
    try:
        db.flush()
    except (StaleDataError, IntegrityError) as exc:
        db.rollback()
        raise HTTPException(409, "Ekip değişti, atamayı yeniden kontrol edin.") from exc
    save(db, History(task_id=task.id, actor_id=user.id, status=task.status))
    db.refresh(task)
    return task


def visible(user):
    q = select(Task)
    if user.role == "ekip_uyesi":
        q = q.where(
            Task.team_id.in_(member_teams(user)),
            (Task.assignee_id.is_(None)) | (Task.assignee_id == user.id),
        )
    return q


@router.get("/tasks")
def tasks(db: DB, user: Actor):
    return db.scalars(visible(user).order_by(Task.id)).all()


def find_task(db, user, id):
    task = db.scalar(visible(user).where(Task.id == id))
    if not task:
        raise HTTPException(404, "Görev bulunamadı")
    return task


@router.get("/tasks/{id}/history")
def history(id: int, db: DB, user: Actor):
    find_task(db, user, id)
    return db.scalars(
        select(History).where(History.task_id == id).order_by(History.id)
    ).all()


class Transition(Input):
    status: Literal["devam_ediyor", "tamamlandi", "iptal"]


@router.patch("/tasks/{id}/status")
def change(id: int, body: Transition, db: DB, user: Actor):
    task = find_task(db, user, id)
    if user.role == "ekip_uyesi" and body.status == "iptal":
        raise HTTPException(403, "İptal yetkisi yok")
    if body.status not in {
        "atandi": ["devam_ediyor", "iptal"],
        "devam_ediyor": ["tamamlandi", "iptal"],
    }.get(task.status, []):
        raise HTTPException(409, "Geçersiz durum geçişi")
    task.status = body.status
    if task.status == "devam_ediyor":
        task.started_at = now()
    else:
        task.finished_at = now()
    save(db, History(task_id=id, actor_id=user.id, status=task.status))
    db.refresh(task)
    return task


@router.get("/teams/{team_id}/members")
def members(team_id: int, db: DB, user: Actor):
    get_or_404(db, Team, team_id)
    if user.role == "ekip_uyesi" and not db.get(Member, (team_id, user.id)):
        raise HTTPException(403, "Bu ekibe erişemezsiniz")
    q = (
        select(User.id, User.name, Member.joined_at)
        .join(Member, User.id == Member.user_id)
        .where(Member.team_id == team_id)
        .order_by(User.id)
    )
    return [dict(row) for row in db.execute(q).mappings()]


@router.put("/teams/{team_id}/members/{user_id}")
def add_member(team_id: int, user_id: int, db: DB, user: Manager):
    team = get_or_404(db, Team, team_id)
    member = get_or_404(db, User, user_id)
    if member.role != "ekip_uyesi":
        raise HTTPException(422, "Sadece ekip üyesi eklenebilir")
    if not db.get(Member, (team_id, user_id)):
        if (
            db.scalar(
                select(func.count())
                .select_from(Member)
                .where(Member.team_id == team_id)
            )
            >= 200
        ):
            raise HTTPException(409, "Ekip kapasitesi doldu")
        team.version += 1
        save(db, Member(team_id=team_id, user_id=user_id))
    return team_info(db, team)


@router.delete("/teams/{team_id}/members/{user_id}")
def remove_member(team_id: int, user_id: int, db: DB, user: Manager):
    team = get_or_404(db, Team, team_id)
    member = get_or_404(db, Member, (team_id, user_id))
    idle(db, team)
    team.version += 1
    db.delete(member)
    save(db, team)
    return team_info(db, team)
