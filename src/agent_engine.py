"""
SEO-Agentica — Custom Multi-Agent Orchestrator
Hand-crafted async agent engine without heavy frameworks.
Demonstrates production-grade agent design for AI engineering interviews.
"""

from __future__ import annotations

import asyncio
import json
import re
from typing import AsyncGenerator, List

import httpx
from pydantic import ValidationError

from src.models import (
    AuditAgentOutput,
    CrawlResult,
    OptimizedCopy,
    SEOReport,
    SemanticAgentOutput,
    SupervisorOutput,
    ValidationCheck,
)

OLLAMA_BASE = "http://localhost:11434"
# Model assignments based on benchmark results (speed vs reasoning)
FAST_MODEL   = "gemma3:1b"   # Auditor — fast structural extraction
STRONG_MODEL = "phi4-mini"   # All reasoning + generation agents


# ---------------------------------------------------------------------------
# Low-level Ollama helper (async, structured output)
# ---------------------------------------------------------------------------

async def _ollama_structured(
    model: str,
    system: str,
    prompt: str,
    schema: dict,
    temperature: float = 0.2,
    max_tokens: int = 1200,
) -> dict:
    """
    Call Ollama generate API with JSON Schema mode.
    Returns raw dict; caller is responsible for Pydantic validation.
    """
    payload = {
        "model": model,
        "system": system,
        "prompt": prompt,
        "stream": False,
        "format": schema,
        "options": {
            "temperature": temperature,
            "top_p": 0.9,
            "num_predict": max_tokens,
        },
    }
    async with httpx.AsyncClient(timeout=180.0) as client:
        resp = await client.post(f"{OLLAMA_BASE}/api/generate", json=payload)
        resp.raise_for_status()

    raw = resp.json().get("response", "").strip()
    # Strip accidental markdown fences
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)
    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        # Surface the first 300 chars of the bad response to help debugging
        raise ValueError(
            f"JSON decode failed: {e}. "
            f"Raw response preview: {raw[:300]!r}"
        ) from e


# ---------------------------------------------------------------------------
# Agent 1 — DOM Auditor  (gemma3:1b)
# ---------------------------------------------------------------------------

async def run_auditor_agent(
    crawl: CrawlResult,
    log: List[str],
) -> AuditAgentOutput:
    log.append("🔍 [Auditor Agent] Starting structural SEO audit with gemma3:1b…")

    system = (
        "You are a senior technical SEO auditor. "
        "Analyse the provided webpage metadata and produce a strict JSON audit report. "
        "Be precise with numeric scores. Never add prose outside the JSON schema."
    )
    prompt = f"""
Perform a full technical SEO audit on this page:

URL: {crawl.url}
Title: {crawl.title or 'MISSING'}  (length: {len(crawl.title or '')})
Meta Description: {crawl.meta_description or 'MISSING'}  (length: {len(crawl.meta_description or '')})
H1 Tags ({len(crawl.h1_tags)}): {crawl.h1_tags}
H2 Tags ({len(crawl.h2_tags)}): {crawl.h2_tags[:5]}
Canonical: {crawl.canonical_url or 'MISSING'}
Robots Meta: {crawl.robots_meta or 'not set'}
Word Count: {crawl.word_count}
Images: {crawl.image_count} total, {crawl.images_missing_alt} missing alt text
Internal Links: {crawl.internal_links} | External Links: {crawl.external_links}
Lang Attribute: {crawl.lang or 'MISSING'}
Page Load Time: {crawl.load_time_ms}ms

Identify issues with severity (critical/warning/info/pass), score each category 0-100,
calculate an overall_score, and write a 2-sentence summary.
"""

    schema = AuditAgentOutput.model_json_schema()
    for attempt in range(3):
        try:
            raw = await _ollama_structured(FAST_MODEL, system, prompt, schema)
            result = AuditAgentOutput(**raw)
            log.append(f"✅ [Auditor Agent] Done. Overall SEO score: {result.overall_score:.0f}/100")
            return result
        except (ValidationError, Exception) as e:
            log.append(f"⚠️  [Auditor Agent] Attempt {attempt+1} failed: {str(e)[:80]}")
            if attempt == 2:
                raise RuntimeError(f"Auditor agent failed after 3 attempts: {e}")
    raise RuntimeError("Unreachable")


# ---------------------------------------------------------------------------
# Agent 2 — Semantic Keyword Agent  (phi4-mini)
# ---------------------------------------------------------------------------

async def run_semantic_agent(
    crawl: CrawlResult,
    log: List[str],
) -> SemanticAgentOutput:
    log.append("🧠 [Semantic Agent] Analysing keyword clusters and search intent with phi4-mini…")

    system = (
        "You are a semantic SEO strategist with expertise in keyword research, "
        "search intent classification, and topical authority. "
        "Always respond with valid JSON matching the exact schema provided."
    )
    prompt = f"""
Analyse this webpage for semantic SEO opportunities:

URL: {crawl.url}
Title: {crawl.title}
H1: {crawl.h1_tags}
H2 Headings: {crawl.h2_tags[:8]}
Content Sample (first 2000 chars):
{crawl.page_text_sample}

Tasks:
1. Detect the main topic of this page.
2. Cluster keywords by theme (max 5 clusters), each with primary + related keywords and search intent.
3. Identify semantic gaps — topics a competitor page would cover but this page misses.
4. Suggest LSI keywords to add naturally into the copy.
5. Rate content depth 0-100.
"""

    schema = SemanticAgentOutput.model_json_schema()
    for attempt in range(3):
        try:
            raw = await _ollama_structured(STRONG_MODEL, system, prompt, schema, temperature=0.3)
            result = SemanticAgentOutput(**raw)
            log.append(
                f"✅ [Semantic Agent] Done. Topic: '{result.detected_topic}' | "
                f"Clusters: {len(result.keyword_clusters)} | Gaps: {len(result.semantic_gaps)}"
            )
            return result
        except (ValidationError, Exception) as e:
            log.append(f"⚠️  [Semantic Agent] Attempt {attempt+1} failed: {str(e)[:80]}")
            if attempt == 2:
                raise RuntimeError(f"Semantic agent failed after 3 attempts: {e}")
    raise RuntimeError("Unreachable")


# ---------------------------------------------------------------------------
# Agent 3 — Copywriter & Optimizer Agent  (phi4-mini)
# ---------------------------------------------------------------------------

async def run_copywriter_agent(
    crawl: CrawlResult,
    audit: AuditAgentOutput,
    keywords: SemanticAgentOutput,
    log: List[str],
) -> OptimizedCopy:
    log.append("✍️  [Copywriter Agent] Generating optimized copy and JSON-LD schema with phi4-mini…")

    primary_kw = keywords.keyword_clusters[0].primary_keyword if keywords.keyword_clusters else ""
    issues_str = "\n".join(
        f"- [{i.severity}] {i.category}: {i.message}" for i in audit.issues[:8]
    )

    system = (
        "You are an expert SEO copywriter and schema markup specialist. "
        "Write compelling, keyword-rich copy within exact character limits. "
        "Generate valid JSON-LD structured data. Respond only with JSON matching the schema."
    )
    prompt = f"""
Based on the audit and keyword research, rewrite this page's SEO metadata and generate schema markup.

Original:
  Title: {crawl.title or 'None'} ({len(crawl.title or '')} chars)
  Meta: {crawl.meta_description or 'None'} ({len(crawl.meta_description or '')} chars)
  H1: {crawl.h1_tags}
  URL: {crawl.url}

Primary Keyword: {primary_kw}
LSI Keywords: {keywords.lsi_keywords[:6]}
Topic: {keywords.detected_topic}

Issues to fix:
{issues_str}

Rules:
- new_title: max 60 chars, include primary keyword near the start
- new_meta_description: max 160 chars, include a CTA and primary keyword
- new_h1: compelling, keyword-rich heading
- json_ld_schema: a VALID JSON OBJECT (not a string) with @context, @type and all required fields
  (choose the best @type for this page: Article, WebSite, LocalBusiness, Product, FAQPage, etc.)
- schema_type: the @type string you used (e.g. "Article")
- improvement_notes: 3-5 short bullet points explaining each change
"""

    schema = OptimizedCopy.model_json_schema()
    for attempt in range(3):
        try:
            raw = await _ollama_structured(STRONG_MODEL, system, prompt, schema, temperature=0.4, max_tokens=1500)
            result = OptimizedCopy(**raw)
            log.append(
                f"[Copywriter Agent] Done. "
                f"Title: '{result.new_title}' ({len(result.new_title)} chars) | "
                f"Schema: {result.schema_type}"
            )
            return result
        except (ValidationError, Exception) as e:
            log.append(f"[Copywriter Agent] Attempt {attempt+1} failed: {str(e)[:120]}")
            if attempt == 2:
                raise RuntimeError(f"Copywriter agent failed after 3 attempts: {e}")
    raise RuntimeError("Unreachable")


# ---------------------------------------------------------------------------
# Agent 4 — Supervisor & Validator  (phi4-mini)
# ---------------------------------------------------------------------------

async def run_supervisor_agent(
    optimized: OptimizedCopy,
    log: List[str],
) -> SupervisorOutput:
    log.append("🔬 [Supervisor Agent] Running quality checks and validation with phi4-mini…")

    system = (
        "You are a quality assurance supervisor for SEO outputs. "
        "Perform strict compliance checks and return a structured validation report as JSON."
    )

    # Pre-compute deterministic checks locally to ground the agent
    title_len_ok = len(optimized.new_title) <= 60
    meta_len_ok  = len(optimized.new_meta_description) <= 160
    # json_ld_schema is now a Dict — serialize to string before slicing for prompt
    schema_preview = json.dumps(optimized.json_ld_schema, indent=2)[:500]

    prompt = f"""
Validate these AI-generated SEO outputs for quality and compliance:

Title: "{optimized.new_title}" ({len(optimized.new_title)} chars, limit 60)
Meta Description: "{optimized.new_meta_description}" ({len(optimized.new_meta_description)} chars, limit 160)
H1: "{optimized.new_h1}"
JSON-LD Schema Type: {optimized.schema_type}
JSON-LD Schema (preview):
{schema_preview}

Pre-computed checks:
  - title_length_ok: {title_len_ok}
  - meta_length_ok: {meta_len_ok}

Perform ALL of these checks:
1. Confirm title length is within 60 chars (use the pre-computed value)
2. Confirm meta length is within 160 chars (use the pre-computed value)
3. Check if JSON-LD schema appears syntactically valid
4. Detect any keyword stuffing (keyword repeated 3+ times unnaturally)
5. Run 3-5 named checks and record each as passed/failed
6. Give final verdict: 'approved' or 'needs_revision'
7. Give a quality_score 0-100
"""

    schema = SupervisorOutput.model_json_schema()
    for attempt in range(3):
        try:
            raw = await _ollama_structured(STRONG_MODEL, system, prompt, schema, temperature=0.1)
            result = SupervisorOutput(**raw)
            log.append(
                f"✅ [Supervisor Agent] Done. Verdict: {result.final_verdict.upper()} | "
                f"Quality score: {result.quality_score:.0f}/100"
            )
            return result
        except (ValidationError, Exception) as e:
            log.append(f"⚠️  [Supervisor Agent] Attempt {attempt+1} failed: {str(e)[:80]}")
            if attempt == 2:
                raise RuntimeError(f"Supervisor agent failed after 3 attempts: {e}")
    raise RuntimeError("Unreachable")


# ---------------------------------------------------------------------------
# Orchestrator — runs all 4 agents in sequence and streams logs
# ---------------------------------------------------------------------------

async def run_seo_pipeline(
    crawl: CrawlResult,
) -> AsyncGenerator[str, None]:
    """
    Main orchestration loop. Yields newline-delimited JSON log events for SSE.
    On completion yields a final event with the full SEOReport.
    """
    logs: List[str] = []
    flushed = 0  # track how many log lines have already been streamed

    def _emit(msg: str) -> str:
        logs.append(msg)
        return json.dumps({"type": "log", "message": msg})

    async def _flush():
        """Yield any log lines appended since last flush."""
        nonlocal flushed
        # This is a helper that yields — we call it manually after each agent
        for line in logs[flushed:]:
            yield json.dumps({"type": "log", "message": line})
        flushed = len(logs)

    yield _emit(f"[Orchestrator] Starting SEO pipeline for: {crawl.url}")
    yield _emit(f"[Orchestrator] Crawl complete -- {crawl.word_count} words, status {crawl.status_code}")
    flushed = len(logs)

    # Run agents sequentially (each depends on the previous output)
    try:
        audit = await run_auditor_agent(crawl, logs)
        for line in logs[flushed:]:
            yield json.dumps({"type": "log", "message": line})
        flushed = len(logs)

        keywords = await run_semantic_agent(crawl, logs)
        for line in logs[flushed:]:
            yield json.dumps({"type": "log", "message": line})
        flushed = len(logs)

        optimized = await run_copywriter_agent(crawl, audit, keywords, logs)
        for line in logs[flushed:]:
            yield json.dumps({"type": "log", "message": line})
        flushed = len(logs)

        validation = await run_supervisor_agent(optimized, logs)
        for line in logs[flushed:]:
            yield json.dumps({"type": "log", "message": line})
        flushed = len(logs)

    except Exception as e:
        yield json.dumps({"type": "error", "message": str(e)})
        return

    # Serialize json_ld_schema Dict -> JSON string for the frontend
    report = SEOReport(
        url=crawl.url,
        crawl=crawl,
        audit=audit,
        keywords=keywords,
        optimized=optimized,
        validation=validation,
        agent_logs=logs,
    )

    yield json.dumps({"type": "complete", "report": report.model_dump()})
