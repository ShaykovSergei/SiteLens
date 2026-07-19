"""FastAPI backend для UX Reviewer агента."""

from __future__ import annotations

import sys
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
AGENT_DIR = ROOT / "ux_reviewer"
sys.path.insert(0, str(AGENT_DIR))
load_dotenv(ROOT / ".env")

from agent import run as run_ux_review  # noqa: E402

app = FastAPI(
    title="UX Reviewer API",
    description="Анализ текста сайта и UX-отчёт: плюсы, минусы, 5 рекомендаций",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ReviewRequest(BaseModel):
    url: str = Field(..., min_length=8, description="URL страницы для UX-аудита")


class ReviewResponse(BaseModel):
    pros: list[str]
    cons: list[str]
    recommendations: list[str]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/review", response_model=ReviewResponse)
def review(body: ReviewRequest) -> ReviewResponse:
    """Точка входа веб-API: вызывает агент run(url)."""
    try:
        report = run_ux_review(body.url.strip())
        return ReviewResponse(**report)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc
