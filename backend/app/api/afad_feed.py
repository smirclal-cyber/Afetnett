from fastapi import APIRouter, HTTPException, Response
from app.afad import fetch

router = APIRouter(tags=["Deprem verisi"])


@router.get("/earthquakes/afad")
def afad_feed(response: Response):
    response.headers["Cache-Control"] = "no-store"
    try:
        return fetch()
    except (OSError, ValueError) as exc:
        raise HTTPException(503, "AFAD verisi şu anda alınamıyor.") from exc
