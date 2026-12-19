from dotenv import load_dotenv

load_dotenv()
import json
import logging
import time
import uuid
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager

from app.api.health import router
from app.api.backend import router as backend
from app.db import initialize, engine


class JsonFormatter(logging.Formatter):
    """JSON tek satır günlük çıktısı; extra alanları dahil eder."""

    SKIP_FIELDS = {
        "name", "msg", "args", "levelname", "levelno", "pathname", "filename",
        "module", "exc_info", "exc_text", "stack_info", "lineno", "funcName",
        "created", "msecs", "relativeCreated", "thread", "threadName",
        "processName", "process", "asctime", "getMessage", "message",
    }

    def format(self, record):
        entry = {
            "timestamp": self.formatTime(record),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for key, value in record.__dict__.items():
            if key not in self.SKIP_FIELDS and not key.startswith("_"):
                entry[key] = value
        return json.dumps(entry, ensure_ascii=False)


_handler = logging.StreamHandler()
_handler.setFormatter(JsonFormatter())
logger = logging.getLogger("afetnet")
logger.setLevel(logging.INFO)
logger.addHandler(_handler)


@asynccontextmanager
async def lifespan(app):
    initialize(engine)
    yield


app = FastAPI(title="AFETNETT API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    start = time.time()
    response = await call_next(request)
    duration_ms = round((time.time() - start) * 1000, 2)
    logger.info(
        "request",
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "duration_ms": duration_ms,
        },
    )
    response.headers["X-Request-ID"] = request_id
    return response


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    logger.error(
        "unhandled_exception",
        extra={
            "request_id": request_id,
            "error": type(exc).__name__,
        },
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "Sunucu hatası oluştu", "request_id": request_id},
    )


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
