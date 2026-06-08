"""
SEO-Agentica — FastAPI Application
REST + Server-Sent Events (SSE) backend for the multi-agent SEO pipeline.
"""

from __future__ import annotations

import asyncio
import json
from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from src.crawler import crawl_url
from src.agent_engine import run_seo_pipeline


# ---------------------------------------------------------------------------
# App factory
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("[SEO-Agentica] API starting...")
    yield
    print("[SEO-Agentica] API shutting down...")


app = FastAPI(
    title="SEO-Agentica API",
    description=(
        "Autonomous multi-agent SEO audit and optimisation platform "
        "powered by local LLMs (phi4-mini + gemma3:1b via Ollama)."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# Allow the Vite dev server (port 5173) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Request/Response Models
# ---------------------------------------------------------------------------

class AuditRequest(BaseModel):
    url: str


# ---------------------------------------------------------------------------
# Helper: SSE formatter
# ---------------------------------------------------------------------------

def _sse(data: str) -> str:
    """Wrap a string payload in SSE format."""
    return f"data: {data}\n\n"


async def _event_stream(url: str) -> AsyncGenerator[str, None]:
    """
    Drives the full pipeline:
    1. Crawl the URL
    2. Stream agent logs via SSE
    3. Emit the final report as the last event
    """
    # Step 1: Crawl (non-streamed, fast)
    try:
        yield _sse(json.dumps({"type": "log", "message": f"🌐 [Crawler] Fetching {url}…"}))
        crawl = await crawl_url(url)
        yield _sse(json.dumps({
            "type": "log",
            "message": (
                f"✅ [Crawler] Done — HTTP {crawl.status_code} | "
                f"{crawl.word_count} words | load {crawl.load_time_ms}ms"
            )
        }))
    except Exception as e:
        yield _sse(json.dumps({"type": "error", "message": f"Crawl failed: {str(e)}"}))
        return

    # Step 2: Run agent pipeline and stream logs
    async for event_json in run_seo_pipeline(crawl):
        yield _sse(event_json)

    yield _sse(json.dumps({"type": "done"}))


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.get("/")
async def root():
    return {
        "name": "SEO-Agentica",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "stream": "/api/stream?url=<URL>",
            "health": "/api/health",
        },
    }


@app.get("/api/health")
async def health():
    """Quick health check — also validates Ollama is reachable."""
    import httpx
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get("http://localhost:11434/api/tags")
            models = resp.json().get("models", [])
        model_names = [m["name"] for m in models]
        return {
            "status": "ok",
            "ollama": "reachable",
            "models": model_names,
        }
    except Exception as e:
        return {"status": "degraded", "ollama": "unreachable", "error": str(e)}


@app.get("/api/stream")
async def stream_audit(url: str = Query(..., description="The full URL to audit, e.g. https://example.com")):
    """
    Server-Sent Events endpoint.
    Streams agent logs in real-time then emits the final SEO report.
    """
    if not url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="URL must start with http:// or https://")

    return StreamingResponse(
        _event_stream(url),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",  # disable nginx buffering if proxied
        },
    )
