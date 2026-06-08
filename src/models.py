"""
SEO-Agentica — Pydantic v2 Models
All structured schemas for inter-agent communication and API responses.
"""

from __future__ import annotations
from typing import Any, Dict, Optional, List
from enum import Enum
from pydantic import BaseModel, Field, field_validator


# ---------------------------------------------------------------------------
# Shared primitives
# ---------------------------------------------------------------------------

class Severity(str, Enum):
    critical = "critical"
    warning  = "warning"
    info     = "info"
    pass_    = "pass"


class SEOIssue(BaseModel):
    category: str  = Field(description="e.g. 'Title Tag', 'Meta Description', 'Headings'")
    message:  str  = Field(description="Human-readable description of the issue")
    severity: Severity
    current_value: Optional[str] = None
    recommendation: Optional[str] = None


# ---------------------------------------------------------------------------
# Crawler output
# ---------------------------------------------------------------------------

class CrawlResult(BaseModel):
    url:              str
    status_code:      int
    title:            Optional[str]            = None
    meta_description: Optional[str]            = None
    h1_tags:          List[str]                = []
    h2_tags:          List[str]                = []
    h3_tags:          List[str]                = []
    canonical_url:    Optional[str]            = None
    robots_meta:      Optional[str]            = None
    og_title:         Optional[str]            = None
    og_description:   Optional[str]            = None
    word_count:       int                      = 0
    image_count:      int                      = 0
    images_missing_alt: int                    = 0
    internal_links:   int                      = 0
    external_links:   int                      = 0
    page_text_sample: str                      = ""   # First 2000 chars for agents
    lang:             Optional[str]            = None
    load_time_ms:     Optional[float]          = None


# ---------------------------------------------------------------------------
# Agent 1 — Auditor Agent (gemma3:1b)
# ---------------------------------------------------------------------------

class AuditAgentOutput(BaseModel):
    """Fast structural SEO audit — produced by gemma3:1b."""
    issues:           List[SEOIssue]           = []
    title_score:      float = Field(ge=0, le=100, description="0-100 score for title quality")
    meta_score:       float = Field(ge=0, le=100)
    heading_score:    float = Field(ge=0, le=100)
    image_score:      float = Field(ge=0, le=100)
    links_score:      float = Field(ge=0, le=100)
    overall_score:    float = Field(ge=0, le=100)
    summary:          str   = Field(description="2-sentence human summary of the audit")


# ---------------------------------------------------------------------------
# Agent 2 — Semantic Keyword Agent (phi4-mini)
# ---------------------------------------------------------------------------

class KeywordCluster(BaseModel):
    primary_keyword:  str
    # Relaxed: no min_length — small local models often return 1 keyword per cluster
    related_keywords: List[str] = Field(default_factory=list, description="Related keywords for this cluster")
    search_intent:    str       = Field(description="informational | navigational | transactional | commercial")
    monthly_potential: str      = Field(description="Estimated traffic tier: low | medium | high")


class SemanticAgentOutput(BaseModel):
    """Keyword discovery and intent mapping — produced by phi4-mini."""
    detected_topic:         str
    # Relaxed: no min_length — avoids hard failure when model returns 0 clusters
    keyword_clusters:       List[KeywordCluster] = Field(default_factory=list, description="Keyword clusters grouped by topic")
    semantic_gaps:          List[str]            = Field(default_factory=list, description="Topics the page is missing that competitors likely cover")
    lsi_keywords:           List[str]            = Field(default_factory=list, description="Latent Semantic Indexing keywords to add naturally")
    content_depth_score:    float                = Field(ge=0, le=100)
    confidence:             float                = Field(ge=0, le=1, description="Model confidence as a probability 0.0-1.0")

    @field_validator('confidence', mode='before')
    @classmethod
    def normalize_confidence(cls, v: Any) -> float:
        """Local models often return confidence as 0-100 (e.g. 95 instead of 0.95).
        Auto-normalize: any value > 1 is divided by 100.
        """
        v = float(v)
        if v > 1.0:
            v = v / 100.0
        return min(max(v, 0.0), 1.0)  # clamp to [0, 1]


# ---------------------------------------------------------------------------
# Agent 3 — Copywriter & Optimizer Agent (phi4-mini)
# ---------------------------------------------------------------------------

class OptimizedCopy(BaseModel):
    """Optimized SEO copy — produced by phi4-mini."""
    new_title:              str            = Field(description="Optimized page title, max 60 chars")
    new_meta_description:   str            = Field(description="Optimized meta description, max 160 chars")
    new_h1:                 str            = Field(description="Suggested new primary H1 heading")
    # KEY FIX: Dict instead of str — Ollama JSON Schema mode handles nested objects
    # natively. Asking it to escape a full JSON-LD block inside a string reliably
    # breaks small local models like phi4-mini.
    json_ld_schema:         Dict[str, Any] = Field(description="A valid JSON-LD structured data object (will be serialized to JSON in the UI)")
    schema_type:            str            = Field(description="The @type used, e.g. Article, LocalBusiness, FAQPage")
    improvement_notes:      List[str]      = Field(default_factory=list, description="Bullet points explaining each change")


# ---------------------------------------------------------------------------
# Agent 4 — Supervisor & Validator Agent (phi4-mini)
# ---------------------------------------------------------------------------

class ValidationCheck(BaseModel):
    check_name:  str
    passed:      bool
    detail:      str


class SupervisorOutput(BaseModel):
    """Quality and compliance gating — produced by phi4-mini."""
    title_length_ok:       bool
    meta_length_ok:        bool
    schema_valid:          bool
    keyword_stuffing_risk: bool = Field(description="True = keyword stuffing detected")
    checks:                List[ValidationCheck] = []
    final_verdict:         str  = Field(description="approved | needs_revision")
    revision_notes:        Optional[str] = None
    quality_score:         float = Field(ge=0, le=100)


# ---------------------------------------------------------------------------
# Final aggregated report (API response)
# ---------------------------------------------------------------------------

class SEOReport(BaseModel):
    url:          str
    crawl:        CrawlResult
    audit:        AuditAgentOutput
    keywords:     SemanticAgentOutput
    optimized:    OptimizedCopy
    validation:   SupervisorOutput
    agent_logs:   List[str] = []   # Ordered log lines from all agents
