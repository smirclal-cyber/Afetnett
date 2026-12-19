from datetime import datetime, timezone
import json
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.afad import parse
from app.api import afad_feed


def test_afad_utc():
    # AFAD 737581: harita 18 Aralık 00.15.59 TSİ, servis 17 Aralık 21.15.59 UTC
    stamp = datetime(2026, 12, 18, tzinfo=timezone.utc)
    row = dict(
        eventID="737581",
        latitude="37.77617",
        longitude="36.5675",
        depth="6.85",
        magnitude="1.3",
        type="ML",
        date="2026-12-17T21:15:59",
        location="Onikişubat",
    )
    items = parse(json.dumps([row, {}, dict(row, depth="NaN")]), stamp)["events"]
    assert len(items) == 1
    assert items[0]["time"] == int(
        datetime.fromisoformat("2026-12-18T00:15:59+03:00").timestamp() * 1000
    )
    assert items[0]["mag"] == 1.3 and items[0]["lat"] == 37.77617


def test_afad_invalid_response():
    with pytest.raises(ValueError):
        parse("<html>Request Rejected</html>", datetime.now(timezone.utc))


def test_feed(monkeypatch):
    c = TestClient(app)
    path = "/api/v1/earthquakes/afad"
    monkeypatch.setattr(afad_feed, "fetch", lambda: dict(events=[], asOf=123))
    assert c.get(path).json() == dict(events=[], asOf=123)

    def unavailable():
        raise OSError

    monkeypatch.setattr(afad_feed, "fetch", unavailable)
    assert c.get(path).status_code == 503
