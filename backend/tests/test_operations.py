import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db import Base, User, get_db
from app.main import app
from app.security import token


@pytest.fixture
def api(tmp_path):
    engine = create_engine(
        f"sqlite:///{tmp_path}/ops.db", connect_args={"check_same_thread": False}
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
                name="test",
                email=f"u{i}@example.com",
                password_hash="unused",
                role=role,
            )
            db.add(u)
            db.flush()
            headers[i] = {"Authorization": "Bearer " + token(u)}
        db.commit()
    client = TestClient(app)

    def send(method, path, body=None, actor=1, expected=200, params=None):
        res = client.request(
            method,
            "/api/v1/" + path,
            json=body,
            headers=headers.get(actor, {}),
            params=params,
        )
        assert res.status_code == expected, res.text
        if res.content:
            return res.json()

    try:
        yield send
    finally:
        client.close()
        app.dependency_overrides.clear()
        engine.dispose()


disaster = dict(title="Sel", location="Bolu", description="Tatbikat")
team = dict(name="A", specialty="Lojistik", member_ids=[4])
task = dict(title="Kontrol", team_id=1, assignee_id=4, disaster_id=1)
aid = dict(disaster_id=1, item="Su", quantity=3, unit="litre", priority="orta")
high = dict(affected=100_000, injured=10_000, urgency=5, infrastructure=5, spread=5)
stock = dict(warehouse="A", item="Su", quantity=10, threshold=10)


def test_priority(api):
    api("POST", "disasters/1/priority", high, expected=404)
    api("POST", "disasters", disaster, expected=201)
    assert api("POST", "disasters/1/priority", high, expected=201)["score"] == 100
    assert api("GET", "dashboard/kpis")["critical_disasters"] == 1
    # AFETT-39: 50 altı Düşük, 50-74 Orta, 75+ Yüksek. Sıfır puan Düşük'tür.
    low = api("POST", "disasters/1/priority", dict.fromkeys(high, 0), expected=201)
    assert (low["score"], low["level"]) == (0, "dusuk")
    medium = dict(affected=0, injured=0, urgency=5, infrastructure=5, spread=5)
    assert api("POST", "disasters/1/priority", medium, expected=201)["level"] == "orta"
    assert [r["level"] for r in api("GET", "priorities")] == ["orta"]
    assert api("GET", "dashboard/kpis")["critical_disasters"] == 0
    assert len(api("GET", "analytics/disasters")) == 1
    api("DELETE", "disasters/1", expected=409)


def test_teams(api):
    api("POST", "teams", team, 2, 201)
    api("POST", "teams", team, expected=409)
    api("PUT", "teams/1", dict(team, member_ids=[99]), expected=422)
    assert api("GET", "teams", actor=4)[0]["available"]
    api("PUT", "teams/1", dict(team, member_ids=[5]))
    assert api("GET", "teams", actor=4) == []
    assert api("GET", "teams", actor=5)[0]["member_ids"] == [5]


def setup_task(api):
    api("POST", "disasters", disaster, 3, 201)
    api("POST", "teams", team, 2, 201)
    api("POST", "tasks", task, expected=409)
    api("PUT", "teams/1/assignment", {"disaster_id": 1}, 3)
    api("POST", "tasks", dict(task, assignee_id=5), expected=422)
    api("POST", "tasks", task, 3, 201)


def test_workflow(api):
    setup_task(api)
    api("PUT", "teams/1/assignment", {"disaster_id": None}, expected=409)
    api("PATCH", "tasks/1/status", {"status": "tamamlandi"}, 4, 409)
    assert api("PATCH", "tasks/1/status", {"status": "devam_ediyor"}, 4)["started_at"]
    assert api("PATCH", "tasks/1/status", {"status": "tamamlandi"}, 4)["finished_at"]
    assert [r["status"] for r in api("GET", "tasks/1/history", actor=4)] == [
        "atandi",
        "devam_ediyor",
        "tamamlandi",
    ]
    api("PATCH", "tasks/1/status", {"status": "iptal"}, expected=409)
    assert api("PUT", "teams/1/assignment", {"disaster_id": None})["available"]


def test_aid(api):
    api("POST", "disasters", disaster, expected=201)
    api("POST", "aid-requests", aid, 4, 201)
    assert api("GET", "aid-requests", actor=5) == []
    api("PATCH", "aid-requests/1/status", {"status": "karsilandi"}, 3, 409)
    api("PATCH", "aid-requests/1/status", {"status": "onaylandi"}, 3)
    api("PATCH", "aid-requests/1/status", {"status": "karsilandi"}, 3, 422)
    row = api("PUT", "stock/levels", dict(stock, unit="litre"))
    api(
        "PATCH",
        "aid-requests/1/status",
        {"status": "karsilandi", "warehouse_id": row["warehouse_id"]},
        3,
    )
    assert api("GET", "stock/levels")[0]["quantity"] == 7
    assert api("GET", "aid-requests", actor=4)[0]["status"] == "karsilandi"


@pytest.mark.parametrize("n", [0, 9, 10, 11])
def test_alerts(api, n):
    api("PUT", "stock/levels", dict(stock, quantity=n))
    assert len(api("GET", "stock/alerts")) == int(n <= 10)
    api("PUT", "stock/levels", dict(stock, quantity=12))
    assert api("GET", "stock/alerts") == []


def test_kpis_and_report(api):
    setup_task(api)
    api("POST", "tasks", task, 3, 201)
    api("POST", "reports", dict(description="Test", location="Bolu"), 4, 201)
    api("POST", "aid-requests", aid, 4, 201)
    api("PUT", "stock/levels", stock)
    r = api("GET", "dashboard/kpis")
    assert (
        r["active_reports"]
        == r["assigned_teams"]
        == r["pending_aid"]
        == r["critical_stock"]
        == r["disasters"]
        == 1
    )
    assert r["open_tasks"] == 2
    row = api("GET", "analytics/disasters", params={"location": "Bolu"})[0]
    assert row["tasks"] == 2 and row["teams"] == row["aid_requests"] == 1
    assert api("GET", "analytics/disasters", params={"disaster_id": 2}) == []


@pytest.mark.parametrize(
    "method,path,body",
    [
        ("POST", "teams", team),
        ("PUT", "stock/levels", stock),
        ("GET", "stock/alerts", None),
        ("GET", "dashboard/kpis", None),
        ("GET", "analytics/disasters", None),
        ("POST", "tasks", task),
        ("PUT", "teams/1/assignment", {"disaster_id": 1}),
        ("POST", "disasters/1/priority", high),
        ("PATCH", "aid-requests/1/status", {"status": "onaylandi"}),
    ],
)
def test_roles(api, method, path, body):
    api(method, path, body, 0, 401)
    api(method, path, body, 4, 403)


def test_scope(api):
    setup_task(api)
    assert api("GET", "tasks", actor=5) == []
    api("GET", "tasks/1/history", actor=5, expected=404)
    api("PATCH", "tasks/1/status", {"status": "devam_ediyor"}, 5, 404)
    api("PATCH", "tasks/1/status", {"status": "iptal"}, 4, 403)
    api("POST", "teams", team, 3, 403)
    api("POST", "reports", dict(description="Test", location="Bolu"), 4, 201)
    assert api("GET", "reports", actor=5) == []


@pytest.mark.parametrize(
    "route,payload",
    [
        ("teams", dict(team, name=" ")),
        ("teams", dict(team, member_ids=[4, 4])),
        ("stock/levels", dict(stock, quantity=-1)),
        ("aid-requests", dict(aid, quantity=True)),
        ("aid-requests", dict(aid, quantity=0)),
        ("disasters/1/priority", dict(high, injured=100_001)),
        ("disasters/1/priority", dict(high, spread=6)),
        ("tasks", dict(task, team_id="1 OR 1=1")),
    ],
)
def test_validation(api, route, payload):
    api("PUT" if route == "stock/levels" else "POST", route, payload, expected=422)


def test_parameter_binding(api):
    marker = "O'Brien' OR '1'='1"
    api("POST", "disasters", disaster, expected=201)
    assert api("GET", "analytics/disasters", params={"location": marker}) == []
    api("POST", "disasters", dict(disaster, location=marker), expected=201)
    assert [
        r["id"] for r in api("GET", "analytics/disasters", params={"location": marker})
    ] == [2]
    assert len(api("GET", "disasters")) == 2
    data = dict(
        email="test@example.com",
        password="HiddenPassword123",
        role="admin",
        name="Test",
    )
    assert data["password"] not in str(api("POST", "auth/register", data, 0, 422))


def test_aid_priority_kritik_accepted(api):
    """AFETT-39: aid_requests.priority 'kritik' değerini kabul eder; priorities.level ile ayrı sistem."""
    api("POST", "disasters", disaster, expected=201)
    krit = dict(aid, priority="kritik")
    res = api("POST", "aid-requests", krit, 4, 201)
    assert res["priority"] == "kritik"


def test_priority_level_never_kritik(api):
    """AFETT-39: priorities.level yalnızca dusuk/orta/yuksek döner; 'kritik' asla dönmez."""
    api("POST", "disasters", disaster, expected=201)
    high = dict(affected=100_000, injured=10_000, urgency=5, infrastructure=5, spread=5)
    res = api("POST", "disasters/1/priority", high, expected=201)
    assert res["level"] == "yuksek"
    assert res["level"] != "kritik"
    levels = {r["level"] for r in api("GET", "priorities")}
    assert levels <= {"dusuk", "orta", "yuksek"}
    assert "kritik" not in levels
