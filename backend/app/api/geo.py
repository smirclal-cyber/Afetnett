from datetime import date
from typing import Literal
from fastapi import APIRouter
from pydantic import Field
from sqlalchemy import Column, Integer, Float, Date, Unicode, ForeignKey, select
from app.db import Base, Disaster, Report
from app.api.backend import Input, get_or_404
from app.api.coordination import DB, Staff, Name, save

router = APIRouter(tags=["Harita"])


class Place(Base):
    __tablename__ = "event_locations"
    id = Column(Integer, primary_key=True)
    disaster_id = Column(ForeignKey("disasters.id", ondelete="CASCADE"), nullable=True)
    report_id = Column(ForeignKey("reports.id", ondelete="CASCADE"), nullable=True)
    lat = Column(Float, nullable=False)
    lon = Column(Float, nullable=False)
    category = Column(Unicode(120), nullable=False)
    day = Column(Date, nullable=False)


class Coordinates(Input):
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    category: Name
    day: date


@router.get("/locations")
def locations(db: DB, user: Staff):
    return db.scalars(select(Place).order_by(Place.id)).all()


@router.put("/locations/{kind}/{id}")
def locate(
    kind: Literal["disaster", "report"], id: int, body: Coordinates, db: DB, user: Staff
):
    get_or_404(db, Disaster if kind == "disaster" else Report, id)
    key = {kind + "_id": id}
    row = db.scalar(select(Place).filter_by(**key)) or Place(**key)
    for k, v in body.model_dump().items():
        setattr(row, k, v)
    save(db, row)
    db.refresh(row)
    return row
