"""Barcode scanner API and static web UI."""

from __future__ import annotations

import logging
import os
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("scan")

app = FastAPI(
    title="Barcode Scanner API",
    description="Skanerlangan kodlarni qabul qiladi (POST /scan). Statik UI `/` da.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)


def _setup_cors() -> None:
    raw = os.getenv("SCAN_CORS_ORIGINS", "").strip()
    if not raw:
        return
    if raw == "*":
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=False,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        return
    origins = [o.strip() for o in raw.split(",") if o.strip()]
    if not origins:
        return
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


_setup_cors()


class ScanRequest(BaseModel):
    code: str = Field(..., min_length=1, description="Skanerlangan shtrix-kod yoki QR matni")


class ScanResponse(BaseModel):
    ok: bool = True
    received_at: str = Field(..., description="ISO 8601 UTC vaqt")
    code_length: int


@app.get("/health", tags=["Service"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/scan",
    response_model=ScanResponse,
    tags=["Scan"],
    summary="Skaner natijasini yuborish",
    responses={
        200: {"description": "Kod muvaffaqiyatli qabul qilindi"},
        422: {"description": "Noto‘g‘ri JSON yoki `code` bo‘sh"},
    },
)
def scan(body: ScanRequest) -> ScanResponse:
    log.info("scan: code_len=%s preview=%s", len(body.code), body.code[:80])
    now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    return ScanResponse(
        ok=True,
        received_at=now,
        code_length=len(body.code),
    )


@app.get("/", include_in_schema=False)
def index() -> Response:
    index_path = STATIC_DIR / "index.html"
    if not index_path.is_file():
        return JSONResponse(
            {"error": "static/index.html topilmadi"},
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    return FileResponse(index_path, media_type="text/html; charset=utf-8")
