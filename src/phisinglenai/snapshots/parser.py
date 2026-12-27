"""Measure coverage of the supplied HTML. Never load links or render the document."""

from dataclasses import dataclass, field
from importlib.metadata import version

from selectolax.lexbor import LexborHTMLParser

from phisinglenai.features.schema import HTML_LIMIT


PARSER_VERSION = (
    f"static-v1/idna-{version('idna')}/psl-tldextract-{version('tldextract')}"
    f"/selectolax-{version('selectolax')}"
)


@dataclass(frozen=True, slots=True)
class Parsed:
    dom: bool
    text: bool
    reason: str
    html: str | None = field(default=None, repr=False)
    # Do not turn user-provided titles into public excerpts.
    title: None = None


def parse(html: str | None) -> Parsed:
    if html is None:
        return Parsed(False, False, "URL_ONLY")
    if not isinstance(html, str):
        return Parsed(False, False, "HTML_INVALID")
    try:
        if len(html) > HTML_LIMIT or len(html.encode("utf-8")) > HTML_LIMIT:
            return Parsed(False, False, "HTML_TOO_LARGE")
        if not html.strip():
            return Parsed(False, False, "HTML_EMPTY")
        if "\x00" in html:
            return Parsed(False, False, "HTML_INVALID")
        tree = LexborHTMLParser(html)
        # Count text on a disposable parse. The original, not a serialization of
        # this stripped tree, must feed the extractor, hash and private object.
        tree.strip_tags(["script", "style", "noscript", "template"], recursive=True)
        has_text = bool(tree.text(separator=" ", strip=True).strip())
    except (ValueError, RuntimeError, OverflowError):
        return Parsed(False, False, "HTML_INVALID")
    return Parsed(True, has_text, "HTML_OK", html)
