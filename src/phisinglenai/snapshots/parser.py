"""Measure coverage of the supplied HTML. Never load links or render the document."""

from dataclasses import dataclass, field
from importlib.metadata import version

from selectolax.lexbor import LexborHTMLParser

from phisinglenai.features.schema import HTML_LIMIT
from phisinglenai.features.web import BRANDS, INPUT, SENSITIVE, URGENT


PARSER_VERSION = (
    f"static-v3/idna-{version('idna')}/psl-tldextract-{version('tldextract')}"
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


# F07 counts html/head/body synthesized by Lexbor. On small, text-only
# fragments, missing resources are not observations about an actual page.
# Limit the new fallback to passive markup. Even a single form, outbound link, script,
# embedded resource or handler must still reach the existing HTML pipeline.
_PASSIVE = frozenset("""
    html head body title main article section header footer aside nav div span
    h1 h2 h3 h4 h5 h6 p br hr strong b i em small blockquote pre code ul li ol
""".split())


def _navigation_only(attrs: dict) -> bool:
    # Do not collapse other paths, queries, scheme-relative URLs or anchors
    # with side effects. A base element also disqualifies the entire page.
    if attrs.keys() - {"href", "id", "class", "name", "title", "aria-label"}:
        return False
    href = (attrs.get("href") or "").strip()
    return href in {"", "/"} or href.startswith("#")


def _text_fragment(tree: LexborHTMLParser) -> bool:
    # Same DOM size boundary as F07's completeness feature. Stop early on
    # ordinary pages and inspect the original tree before stripping scripts.
    count = 0
    for node in tree.root.traverse():
        if node.tag == "-comment":
            continue
        count += 1
        if count >= 10:
            return False
        if node.tag == "a" and _navigation_only(node.attributes):
            continue
        if node.tag not in _PASSIVE:
            return False
        if any(key.startswith("on") or key in {"style", "contenteditable"} for key in node.attributes):
            return False
    # Preserve risk-bearing language even on a tiny passive page.
    text = tree.text(separator=" ", strip=True).lower()
    return not (URGENT.search(text) or INPUT.search(text) or SENSITIVE.search(text)
                or any(brand in text for brand in BRANDS))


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
        fragment = _text_fragment(tree)
        # Count text on a disposable parse. The original, not a serialization of
        # this stripped tree, must feed the extractor, hash and private object.
        tree.strip_tags(["script", "style", "noscript", "template"], recursive=True)
        has_text = bool(tree.text(separator=" ", strip=True).strip())
    except (ValueError, RuntimeError, OverflowError):
        return Parsed(False, False, "HTML_INVALID")
    return Parsed(True, has_text, "HTML_INSUFFICIENT" if fragment else "HTML_OK", html)
