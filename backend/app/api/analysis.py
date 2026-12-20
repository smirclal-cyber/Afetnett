from fastapi import APIRouter
from sqlalchemy import func, or_, select

from app.api.backend import get_or_404
from app.api.coordination import DB, OPEN, Actor, Staff, member_teams, save
from app.db import Disaster, Report
from app.operations import Aid, Priority, Stock, Task, Team
from app.scoring import Factors, level, score

router = APIRouter(tags=["Karar desteği ve raporlar"])


@router.post("/disasters/{id}/priority", status_code=201)
def evaluate(id: int, body: Factors, db: DB, user: Staff):
    get_or_404(db, Disaster, id)
    points = score(body)
    row = Priority(
        disaster_id=id,
        author_id=user.id,
        factors=body.model_dump_json(),
        score=points,
        level=level(points),
    )
    save(db, row)
    return dict(
        id=row.id,
        disaster_id=id,
        score=points,
        level=row.level,
        notice="Eğitim amaçlı karar desteği. İnsan değerlendirmesi gerekir.",
    )


def latest():
    return select(func.max(Priority.id)).group_by(Priority.disaster_id)


@router.get("/priorities")
def priorities(db: DB, user: Staff):
    rows = db.scalars(
        select(Priority)
        .where(Priority.id.in_(latest()))
        .order_by(Priority.score.desc(), Priority.disaster_id)
    )
    return [
        dict(
            disaster_id=r.disaster_id,
            score=r.score,
            level=r.level,
            created_at=r.created_at,
            factors=Factors.model_validate_json(r.factors),
            decision_support_only=True,
        )
        for r in rows
    ]


@router.get("/dashboard/kpis")
def kpis(db: DB, user: Staff):
    def count(model, *where):
        return db.scalar(select(func.count()).select_from(model).where(*where))

    return dict(
        disasters=count(Disaster),
        active_reports=count(Report, Report.status.in_(["bekliyor", "inceleniyor"])),
        available_teams=count(Team, Team.disaster_id.is_(None)),
        assigned_teams=count(Team, Team.disaster_id.is_not(None)),
        open_tasks=count(Task, Task.status.in_(OPEN)),
        completed_tasks=count(Task, Task.status == "tamamlandi"),
        pending_aid=count(Aid, Aid.status.in_(["bekliyor", "onaylandi"])),
        stock_items=count(Stock),
        critical_stock=count(Stock, Stock.quantity <= Stock.threshold),
        critical_disasters=count(
            Priority, Priority.id.in_(latest()), Priority.level == "yuksek"
        ),
    )


def _disaster_summary_query(
    user, disaster_id: int | None = None, location: str | None = None
):
    is_member = user.role == "ekip_uyesi"
    my_teams = member_teams(user) if is_member else None

    def total(model, *where):
        return (
            select(func.count())
            .select_from(model)
            .where(model.disaster_id == Disaster.id, *where)
            .scalar_subquery()
        )

    team_filter = (Team.id.in_(my_teams),) if is_member else ()
    task_filter = (
        (
            Task.team_id.in_(my_teams),
            (Task.assignee_id.is_(None)) | (Task.assignee_id == user.id),
        )
        if is_member
        else ()
    )
    aid_filter = (Aid.user_id == user.id,) if is_member else ()

    q = select(
        Disaster.id,
        Disaster.title,
        Disaster.location,
        Disaster.created_at,
        Priority.score,
        Priority.level,
        total(Team, *team_filter).label("teams"),
        total(Task, *task_filter).label("tasks"),
        total(Task, Task.status == "tamamlandi", *task_filter).label("completed"),
        total(Aid, *aid_filter).label("aid_requests"),
    ).outerjoin(
        Priority, (Priority.disaster_id == Disaster.id) & Priority.id.in_(latest())
    )
    if is_member:
        team_disasters = select(Team.disaster_id).where(
            Team.id.in_(my_teams), Team.disaster_id.is_not(None)
        )
        task_disasters = select(Task.disaster_id).where(Task.assignee_id == user.id)
        q = q.where(
            or_(Disaster.id.in_(team_disasters), Disaster.id.in_(task_disasters))
        )
    if disaster_id is not None:
        q = q.where(Disaster.id == disaster_id)
    if location is not None:
        q = q.where(Disaster.location == location)
    return q.order_by(Disaster.id)


@router.get("/analytics/disasters")
def disaster_report(
    db: DB, user: Staff, disaster_id: int | None = None, location: str | None = None
):
    q = _disaster_summary_query(user, disaster_id=disaster_id, location=location)
    return [dict(row) for row in db.execute(q).mappings()]


@router.get("/analytics/disasters-summary")
def disaster_summary(
    db: DB, user: Actor, disaster_id: int | None = None, location: str | None = None
):
    """Afet rapor ekranı için afet bazlı özet veri.

    Staff rolleri tüm afetlerin özetini görür. ekip_uyesi yalnızca kendi
    ekibine veya kendisine görev atanmış afetleri ve kendi kapsamındaki
    sayımları görebilir.
    """
    q = _disaster_summary_query(user, disaster_id=disaster_id, location=location)
    return [dict(row) for row in db.execute(q).mappings()]


@router.get("/disasters/{id}/priorities")
def priority_history(id: int, db: DB, user: Staff):
    """AFETT-42. Faktörler ve kaydeden kişi dahil tüm değerlendirmeler."""
    get_or_404(db, Disaster, id)
    return [
        dict(
            id=p.id,
            score=p.score,
            level=p.level,
            author_id=p.author_id,
            created_at=p.created_at,
            factors=Factors.model_validate_json(p.factors),
            decision_support_only=True,
        )
        for p in db.scalars(
            select(Priority).filter_by(disaster_id=id).order_by(Priority.id.desc())
        )
    ]
