"""
SEO-Agentica — Async Web Crawler
Fetches page HTML with httpx and parses SEO signals with BeautifulSoup4.
"""

from __future__ import annotations

import asyncio
import time
from typing import Optional
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

from src.models import CrawlResult

# Browser-like headers to avoid simple bot blocks
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


async def crawl_url(url: str, timeout: float = 15.0) -> CrawlResult:
    """
    Asynchronously fetch a URL and extract all SEO-relevant signals.
    Returns a CrawlResult model ready for the agent pipeline.
    """
    start = time.monotonic()

    async with httpx.AsyncClient(
        headers=HEADERS,
        follow_redirects=True,
        timeout=timeout,
    ) as client:
        response = await client.get(url)

    elapsed_ms = (time.monotonic() - start) * 1000
    html       = response.text
    soup       = BeautifulSoup(html, "html.parser")
    parsed_url = urlparse(url)

    # ── Title ────────────────────────────────────────────────────────────────
    title_tag   = soup.find("title")
    title       = title_tag.get_text(strip=True) if title_tag else None

    # ── Meta Description ─────────────────────────────────────────────────────
    meta_desc_tag = soup.find("meta", attrs={"name": lambda x: x and x.lower() == "description"})
    meta_desc = meta_desc_tag.get("content", "").strip() if meta_desc_tag else None

    # ── Canonical ─────────────────────────────────────────────────────────────
    canonical_tag = soup.find("link", attrs={"rel": lambda x: x and "canonical" in x})
    canonical = canonical_tag.get("href", "").strip() if canonical_tag else None

    # ── Robots meta ───────────────────────────────────────────────────────────
    robots_tag = soup.find("meta", attrs={"name": lambda x: x and x.lower() == "robots"})
    robots = robots_tag.get("content", "").strip() if robots_tag else None

    # ── Open Graph ────────────────────────────────────────────────────────────
    og_title_tag = soup.find("meta", property="og:title")
    og_title = og_title_tag.get("content", "").strip() if og_title_tag else None

    og_desc_tag = soup.find("meta", property="og:description")
    og_desc = og_desc_tag.get("content", "").strip() if og_desc_tag else None

    # ── Lang attr ─────────────────────────────────────────────────────────────
    html_tag = soup.find("html")
    lang = html_tag.get("lang") if html_tag else None

    # ── Heading hierarchy ─────────────────────────────────────────────────────
    h1_tags = [h.get_text(strip=True) for h in soup.find_all("h1")]
    h2_tags = [h.get_text(strip=True) for h in soup.find_all("h2")]
    h3_tags = [h.get_text(strip=True) for h in soup.find_all("h3")]

    # ── Images ────────────────────────────────────────────────────────────────
    all_images     = soup.find_all("img")
    images_no_alt  = [
        img for img in all_images
        if not img.get("alt") or not img.get("alt", "").strip()
    ]

    # ── Links ─────────────────────────────────────────────────────────────────
    base_domain = parsed_url.netloc
    internal_links = 0
    external_links = 0
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if href.startswith("#") or href.startswith("javascript:"):
            continue
        abs_href = urljoin(url, href)
        link_domain = urlparse(abs_href).netloc
        if link_domain == base_domain:
            internal_links += 1
        else:
            external_links += 1

    # ── Body text ─────────────────────────────────────────────────────────────
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    body_text  = soup.get_text(separator=" ", strip=True)
    word_count = len(body_text.split())
    # First 2000 chars for agent context without wasting tokens
    text_sample = body_text[:2000]

    return CrawlResult(
        url=url,
        status_code=response.status_code,
        title=title,
        meta_description=meta_desc,
        h1_tags=h1_tags,
        h2_tags=h2_tags,
        h3_tags=h3_tags,
        canonical_url=canonical,
        robots_meta=robots,
        og_title=og_title,
        og_description=og_desc,
        word_count=word_count,
        image_count=len(all_images),
        images_missing_alt=len(images_no_alt),
        internal_links=internal_links,
        external_links=external_links,
        page_text_sample=text_sample,
        lang=lang,
        load_time_ms=round(elapsed_ms, 1),
    )
