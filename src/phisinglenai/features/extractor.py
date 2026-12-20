"""Serving interface shared with the offline extraction pipeline."""
from .schema import A, NAMES, HTML_LIMIT
from .web import extract


def snapshot_features(url: str, html: str | None = None):
    reason = None
    if not html or not html.strip():
        reason = "HTML_MISSING"
    elif len(html.encode()) > HTML_LIMIT:
        reason = "HTML_TOO_LARGE"
    values = extract(url, None if reason else html)[-1]
    names = A if reason else NAMES
    return dict(zip(names, values, strict=True)), reason
