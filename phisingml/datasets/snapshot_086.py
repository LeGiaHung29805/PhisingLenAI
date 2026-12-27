"""Measure only saved markup. No browser, requests, script evaluation or form submission."""
from collections import defaultdict
import re

from . import dom_059 as dom
from .content_073 import attrs, clean, words


ERROR = re.compile(
    r"\b(?:404|403|502|503|not found|forbidden|access denied|bad gateway|site suspended|"
    r"website suspended|account suspended|service unavailable|page unavailable|domain expired|"
    r"không tìm thấy trang|truy cập bị từ chối)\b")
CHALLENGE = re.compile(
    r"\b(?:just a moment|checking your browser|verify you are human|security check|"
    r"attention required|enable javascript and cookies|xác minh bạn là con người)\b")
IDENTITY = re.compile(r"(?<![a-z])(?:e[ _-]?mail|user[ _-]?name|user[ _-]?id|login[ _-]?id|tên đăng nhập)(?![a-z])")
NAMES = (
    "body_empty", "body_short", "error_hint", "challenge_hint", "script", "thin_script",
    "thin_iframe", "input_identity", "identity_only", "input_sensitive", "request_no_form",
    "request_form", "request_absent_empty", "request_unresolved", "request_external",
    "request_internal", "request_override", "request_event", "request_external_only_identity",
    "no_submit_destination", "target_known", "target_heading", "target_text", "target_alt",
    "target_host", "target_on_page",
)


def source_evidence(target, tree, body, host):
    """Source metadata, strictly isolated from any model or feature comparison."""
    phrase = clean(target or "")
    if len(phrase) < 3 or phrase in {"unknown", "none", "null", "n/a", "other", "generic", "unidentified"}:
        return set()
    match = re.compile(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)").search
    flags = {"target_known"}
    if any(match(words(n)) for n in tree.css("title,h1")):
        flags.add("target_heading")
    if match(body):
        flags.add("target_text")
    if any(match(clean(attrs(n, "alt"))) for n in tree.css("img[alt]")):
        flags.add("target_alt")
    if len(flags) > 1:
        flags.add("target_on_page")
    if match(clean(host)):
        flags.add("target_host")
    return flags


def inspect_html(url, html, target):
    doc, host = dom.normalize(url)
    own = dom.domain(host)[0]
    tree = dom.LexborHTMLParser(html)
    script = tree.css_first("script") is not None
    tree.strip_tags(["script", "style", "template", "noscript"])
    body = words(tree.body or tree.root)
    title = " ".join(words(n) for n in tree.css("title"))
    brief = title + (" " + body if len(body) < 400 else "")
    flags = source_evidence(target, tree, body, host)
    short = len(body) < 50
    for name, value in zip(NAMES[:7], (not body, short, ERROR.search(brief), CHALLENGE.search(brief),
                                         script, short and script, short and tree.css_first("iframe")), strict=True):
        if value:
            flags.add(name)
    base = doc
    base_node = tree.css_first("base[href]")
    if base_node is not None:
        base = dom.resolve(doc, attrs(base_node, "href"))[0] or doc
    forms = {f.mem_id: f for f in tree.css("form")}
    ids = {}
    for node in tree.css("[id]"):
        if key := node.attributes.get("id"):
            ids.setdefault(key, forms.get(node.mem_id))
    requests, handlers = set(), set()
    overrides = defaultdict(list)
    for node in tree.css("input,button"):
        a = node.attributes
        if "disabled" in a:
            continue
        kind = (a.get("type") or ("submit" if node.tag == "button" else "text")).lower()
        form = dom.owner(node, ids, forms)
        if kind in ("submit", "image") and form is not None:
            if "formaction" in a:
                overrides[form.mem_id].append(a.get("formaction") or "")
            if a.get("onclick"):
                handlers.add(form.mem_id)
        if node.tag != "input" or kind in ("submit", "hidden", "reset", "button", "image"):
            continue
        desc = attrs(node, "name id autocomplete placeholder aria-label")
        sensitive = kind == "password" or dom.OTP.search(desc) or dom.CARD.search(desc)
        identity = kind == "email" or IDENTITY.search(clean(desc))
        if sensitive:
            flags.add("input_sensitive")
        if identity:
            flags.add("input_identity")
        if sensitive or identity:
            if form is None:
                flags.add("request_no_form")
            else:
                requests.add(form.mem_id)
    if "input_identity" in flags and "input_sensitive" not in flags:
        flags.add("identity_only")
    for key in requests:
        flags.add("request_form")
        a = forms[key].attributes
        if a.get("onsubmit") or key in handlers:
            flags.add("request_event")
        if overrides[key]:
            flags.add("request_override")
        for raw in [a.get("action") or "", *overrides[key]]:
            if not raw.strip():
                flags.add("request_absent_empty")
                continue
            _, dest = dom.resolve(base, raw)
            if not dest:
                flags.add("request_unresolved")
            elif dest == own:
                flags.add("request_internal")
            else:
                flags.add("request_external")
    if {"identity_only", "request_external"} <= flags:
        flags.add("request_external_only_identity")
    if ({"input_identity", "input_sensitive"} & flags and
            not {"request_internal", "request_external"} & flags):
        flags.add("no_submit_destination")
    return [int(k in flags) for k in NAMES]
