from dotenv import load_dotenv

load_dotenv()
import json
import logging
import os
import re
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

_REQUEST_ID_RE = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")


def _safe_request_id(raw: str | None) -> str:
    if raw and _REQUEST_ID_RE.match(raw):
        return raw
    return str(uuid.uuid4())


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
        return json.dumps(entry, ensure_ascii=False, default=str)


_handler = logging.StreamHandler()
_handler.setFormatter(JsonFormatter())
logger = logging.getLogger("afetnet")
logger.setLevel(logging.INFO)
if not logger.handlers:
    logger.addHandler(_handler)

_lifespan_events: list[str] = []


@asynccontextmanager
async def lifespan(app):
    _lifespan_events.append("startup")
    initialize(engine)
    yield
    _lifespan_events.append("shutdown")


app = FastAPI(title="AFETNETT API", version="1.0.0", lifespan=lifespan)

_env = os.getenv("APP_ENV", "development").lower()
_raw_origins = os.getenv("ALLOWED_ORIGINS", "").strip()
if _raw_origins:
    _allowed_origins = [o.strip() for o in _raw_origins.split(",") if o.strip()]
elif _env == "production":
    _allowed_origins = []
else:
    _allowed_origins = [
        "http://127.0.0.1:8000",
        "http://localhost:8000",
        "http://localhost",
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
    expose_headers=["X-Request-ID"],
)


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    request_id = _safe_request_id(request.headers.get("X-Request-ID"))
    request.state.request_id = request_id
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
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return response


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    request_id = getattr(request.state, "request_id", None) or _safe_request_id(
        request.headers.get("X-Request-ID")
    )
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
        headers={
            "X-Request-ID": request_id,
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "Referrer-Policy": "strict-origin-when-cross-origin",
        },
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
