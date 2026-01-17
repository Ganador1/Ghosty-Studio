"""Helpers for fetching and normalizing source documents.

This supports the 'real stories' mode: users provide sources as URLs or local files.
We fetch (best-effort), strip HTML, and cap content length before sending to an LLM.
"""

from __future__ import annotations

import re
import urllib.request
from html.parser import HTMLParser
from pathlib import Path


class _HTMLTextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._chunks: list[str] = []
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs):
        if tag in {"script", "style", "noscript"}:
            self._skip_depth += 1

    def handle_endtag(self, tag: str):
        if tag in {"script", "style", "noscript"} and self._skip_depth > 0:
            self._skip_depth -= 1

    def handle_data(self, data: str):
        if self._skip_depth:
            return
        text = data.strip()
        if text:
            self._chunks.append(text)

    def text(self) -> str:
        return "\n".join(self._chunks)


def _strip_html(html: str) -> str:
    parser = _HTMLTextExtractor()
    parser.feed(html)
    text = parser.text()
    # Collapse excessive whitespace
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def fetch_url_text(url: str, *, timeout_seconds: int = 15, max_chars: int = 50_000) -> tuple[str, str | None]:
    """Fetch a URL and return (text, title).

    Title is best-effort based on the <title> tag.
    """
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "GhostyStudio/0.1 (real stories mode; research)"
        },
    )
    with urllib.request.urlopen(req, timeout=timeout_seconds) as resp:
        raw = resp.read(max_chars * 2)

    # Best-effort decode
    try:
        html = raw.decode("utf-8", errors="ignore")
    except Exception:
        html = str(raw)

    title = None
    title_match = re.search(r"<title[^>]*>(.*?)</title>", html, flags=re.IGNORECASE | re.DOTALL)
    if title_match:
        title = re.sub(r"\s+", " ", title_match.group(1)).strip()

    text = _strip_html(html)
    return text[:max_chars], title


def load_source_text(source: str, *, max_chars: int = 50_000) -> tuple[str, str | None, str | None]:
    """Load a source string.

    Returns (text, url, title). If source looks like a URL, fetch it.
    Otherwise treat it as a local file path.
    """
    if source.startswith("http://") or source.startswith("https://"):
        text, title = fetch_url_text(source, max_chars=max_chars)
        return text, source, title

    path = Path(source)
    text = path.read_text(encoding="utf-8", errors="ignore")
    return text[:max_chars], None, path.name
