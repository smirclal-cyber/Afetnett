"""AFAD's documented UTC event feed. No user-supplied upstream URL."""

import json
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from threading import Lock
from time import monotonic
from urllib.request import urlopen

URL = "https://servisnet.afad.gov.tr/apigateway/deprem/apiv2/event/filter?limit=100&format=json"
_lock = Lock()
_cache = None
_retry_at = 0.0


def parse(raw, stamp):
    rows = json.loads(raw)
    if not isinstance(rows, list) or len(rows) > 100:
        raise ValueError("AFAD yanıtı geçersiz")
    items = []
    for row in rows:
        try:
            instant = datetime.fromisoformat(row["date"])
            if instant.tzinfo is None:
                instant = instant.replace(tzinfo=timezone.utc)
            lat, lon = float(row["latitude"]), float(row["longitude"])
            mag, depth = float(row["magnitude"]), float(row["depth"])
            if not (
                -90 <= lat <= 90
                and -180 <= lon <= 180
                and -5 <= mag <= 12
                and -20 <= depth <= 900
            ):
                continue
            typ = str(row.get("type", "M"))
            items.append(
                dict(
                    id=int(row["eventID"]),
                    time=int(instant.timestamp() * 1000),
                    title=str(row.get("location") or "Konum belirtilmedi")[:180],
                    mag=mag,
                    magType=typ if typ.isalnum() and len(typ) <= 4 else "M",
                    depth=depth,
                    lat=lat,
                    lon=lon,
                )
            )
        except (KeyError, TypeError, ValueError, OverflowError):
            continue
    if rows and not items:
        raise ValueError("AFAD kayıtları okunamadı")
    return {"asOf": int(stamp.timestamp() * 1000), "events": items}


def fetch():
    global _cache, _retry_at
    with _lock:
        if monotonic() < _retry_at:
            if _cache is None:
                raise ValueError("AFAD yanıtı bekleniyor")
            return _cache
        _retry_at = monotonic() + 55
        _cache = None
        with urlopen(URL, timeout=10) as res:
            data = res.read(500001)
            if len(data) > 500000:
                raise ValueError("Yanıt sınırı aşıldı")
            stamp = (
                parsedate_to_datetime(res.headers["Date"])
                if res.headers.get("Date")
                else datetime.now(timezone.utc)
            )
            _cache = parse(data, stamp)
            return _cache
