from dotenv import load_dotenv

load_dotenv()
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.health import router
from app.api.backend import router as backend
from app.db import initialize, engine


@asynccontextmanager
async def lifespan(app):
    initialize(engine)
    yield


app = FastAPI(title="AFETNET API", version="0.4.0", lifespan=lifespan)
app.include_router(router, prefix="/api/v1")
app.include_router(backend, prefix="/api/v1")

from app.api import analysis, support, coordination, geo

for module in (analysis, support, coordination, geo):
    app.include_router(module.router, prefix="/api/v1")
from app.api.afad_feed import router as afad_router

app.include_router(afad_router, prefix="/api/v1")
frontend = Path(__file__).resolve().parent.parent / "frontend"
if not frontend.is_dir():
    frontend = Path(__file__).resolve().parent.parent.parent / "frontend"
if frontend.is_dir():
    app.mount("/", StaticFiles(directory=frontend, html=True), name="frontend")
