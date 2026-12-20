"""Yetkilendirme testleri: /api/v1/analytics/disasters-summary kapsam kontrolü."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db import Base, User, get_db
from app.main import app
from app.security import token


@pytest.fixture
def env(tmp_path):
    engine = create_engine(
        f"sqlite:///{tmp_path}/analytics_auth.db",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(engine)

    def session():
        with factory() as db:
            yield db

    app.dependency_overrides[get_db] = session
    headers = {}
    with factory() as db:
        for i, role in enumerate(
            ["admin", "yonetici", "operator", "ekip_uyesi", "ekip_uyesi"], 1
        ):
            u = User(
                name=f"user{i}",
                email=f"u{i}@example.com",
                password_hash="unused",
                role=role,
            )
            db.add(u)
            db.flush()
            headers[i] = {"Authorization": "Bearer " + token(u)}
        db.commit()
    client = TestClient(app)

    def call(method, path, body=None, actor=1, expected=200, params=None):
        res = client.request(
            method,
            "/api/v1/" + path,
            json=body,
            headers=headers.get(actor, {}),
            params=params,
        )
        assert res.status_code == expected, res.text
        return res.json() if res.content else None

    try:
        yield call
    finally:
        client.close()
        app.dependency_overrides.clear()
        engine.dispose()


def test_disasters_summary_requires_auth(env):
    env("GET", "analytics/disasters-summary", actor=0, expected=401)


def test_disasters_summary_scopes_ekip_uyesi_and_counts(env):
    d1 = env("POST", "disasters", {"title": "Sel A", "description": "d1", "location": "Bolu"}, expected=201)
    d2 = env("POST", "disasters", {"title": "Deprem B", "description": "d2", "location": "Van"}, expected=201)
    d3 = env("POST", "disasters", {"title": "Yangin C", "description": "d3", "location": "Izmir"}, expected=201)

    t1 = env("POST", "teams", {"name": "Ekip1", "specialty": "Arama", "member_ids": [4]}, actor=2, expected=201)
    t2 = env("POST", "teams", {"name": "Ekip2", "specialty": "Saglik", "member_ids": [5]}, actor=2, expected=201)

    env("PUT", f"teams/{t1['id']}/assignment", {"disaster_id": d1["id"]}, actor=3)
    env("PUT", f"teams/{t2['id']}/assignment", {"disaster_id": d2["id"]}, actor=3)

    # d1'de üye 4'ün ekibine ait iki görev (biri genel, biri başka üyeye değil) ve d1'de bir başka ekip
    env("POST", "tasks", {"title": "G1", "disaster_id": d1["id"], "team_id": t1["id"], "assignee_id": 4}, actor=3, expected=201)
    env("POST", "tasks", {"title": "G2", "disaster_id": d1["id"], "team_id": t1["id"], "assignee_id": None}, actor=3, expected=201)
    env("POST", "tasks", {"title": "G3", "disaster_id": d2["id"], "team_id": t2["id"], "assignee_id": 5}, actor=3, expected=201)

    # Yardım talepleri: üye 4 ve üye 5 ayrı ayrı oluşturuyor
    env("POST", "aid-requests", {"disaster_id": d1["id"], "item": "Su", "unit": "litre", "quantity": 5, "priority": "orta"}, actor=4, expected=201)
    env("POST", "aid-requests", {"disaster_id": d1["id"], "item": "Cadirk", "unit": "adet", "quantity": 2, "priority": "yuksek"}, actor=5, expected=201)

    # Staff (admin, yonetici, operator) tüm afetleri görür
    for actor in (1, 2, 3):
        rows = env("GET", "analytics/disasters-summary", actor=actor)
        assert [r["id"] for r in rows] == [d1["id"], d2["id"], d3["id"]]
        assert all("created_at" in r for r in rows)

    # ekip_uyesi 4 yalnızca kendi ekibine atanmış d1'i ve kendi kapsamındaki sayımları görür
    m4_rows = env("GET", "analytics/disasters-summary", actor=4)
    assert [r["id"] for r in m4_rows] == [d1["id"]]
    assert m4_rows[0]["teams"] == 1
    assert m4_rows[0]["tasks"] == 2
    assert m4_rows[0]["aid_requests"] == 1

    # ekip_uyesi 4 doğrudan d2 veya d3'ü filtrelese bile boş sonuç alır
    assert env("GET", "analytics/disasters-summary", actor=4, params={"disaster_id": d2["id"]}) == []
    assert env("GET", "analytics/disasters-summary", actor=4, params={"disaster_id": d3["id"]}) == []

    # ekip_uyesi 5 yalnızca d2'yi görür; d1'deki kendi yardım talebi tek başına afet görünürlüğü açmaz
    m5_rows = env("GET", "analytics/disasters-summary", actor=5)
    assert [r["id"] for r in m5_rows] == [d2["id"]]
    assert m5_rows[0]["teams"] == 1
    assert m5_rows[0]["tasks"] == 1
    assert m5_rows[0]["aid_requests"] == 0

    # /analytics/disasters ucu hâlâ yalnızca Staff yetkili kalmalı
    env("GET", "analytics/disasters", actor=4, expected=403)
    env("GET", "analytics/disasters", actor=5, expected=403)


def test_disasters_summary_includes_direct_task_assignment_only(env):
    """Üye ekipten çıkarılsa bile kendisine atanmış görevin afeti görünür kalır."""
    d1 = env("POST", "disasters", {"title": "Heyelan", "description": "d1", "location": "Rize"}, expected=201)
    env("POST", "disasters", {"title": "Baska", "description": "d2", "location": "Mersin"}, expected=201)
    t1 = env("POST", "teams", {"name": "EkipA", "specialty": "Kurtarma", "member_ids": [4]}, actor=2, expected=201)
    env("PUT", f"teams/{t1['id']}/assignment", {"disaster_id": d1["id"]}, actor=3)
    task = env("POST", "tasks", {"title": "Kontrol", "disaster_id": d1["id"], "team_id": t1["id"], "assignee_id": 4}, actor=3, expected=201)
    env("PATCH", f"tasks/{task['id']}/status", {"status": "devam_ediyor"}, actor=4)
    env("PATCH", f"tasks/{task['id']}/status", {"status": "tamamlandi"}, actor=4)

    # Görev tamamlandığı için üye ekipten çıkarılabilir; doğrudan görev ilişkisi korunur
    env("DELETE", f"teams/{t1['id']}/members/4", actor=2)
    rows = env("GET", "analytics/disasters-summary", actor=4)
    assert [r["id"] for r in rows] == [d1["id"]]
    assert rows[0]["teams"] == 0
