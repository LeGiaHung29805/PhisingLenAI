"""Independent, label-free inventory following the CompPhish v5 data dictionary.

F identifiers from Richa Goenka, CC BY 4.0. Use local lists and static markup.
Never execute a page or request its resources.
"""
from collections import Counter
from functools import lru_cache
from ipaddress import ip_address
import re
from urllib.parse import parse_qsl, urljoin, urlsplit

from rapidfuzz.fuzz import ratio

from phisinglenai.features import web

URL_IDS = tuple(i for i in range(1, 48) if i not in (7, 8, 9))
HTML_IDS = tuple(range(48, 71))
IDS = URL_IDS + HTML_IDS
RISK = re.compile(r"\.(?:exe|msi|bat|cmd|vbs|ps1|jar|scr|app|dmg|pkg|sh|run|bin|py|air|apk|elf|zip|rar|7z)(?:$|[?#&])", re.I)
JS = re.compile(r"\b(?:eval|atob|setTimeout|setInterval)\s*\(|\bkeydown\b|window\.location|"
                r"""['"]\s*\+\s*['"][^'"\n]{0,200}['"]\s*\+""", re.I)
SOCIAL = {"facebook.com", "twitter.com", "x.com", "linkedin.com", "instagram.com"}
SPECIAL = ("@", ",", "$", "%20", "&", "=", "%", "?", "_", "-", ";")
TOKENS = re.compile(r"\w+")


def ip_notation(host):
    try:
        ip_address(host)
        return True
    except ValueError:
        if re.fullmatch(r"[0-9]{1,10}|0x[0-9a-f]{1,8}", host):
            return int(host, 16 if host.startswith("0x") else 10) <= 4294967295
        return False


@lru_cache(maxsize=8192)
def brands(label):
    return {brand for brand in web.BRANDS if ratio(label, brand) > 90}


def url_measures(u, host):
    p = urlsplit(u)
    registered, sub, _ = web.domain(host)
    root = registered.split(".")[0]
    others = set(web.BRANDS) - {root}
    tail = (p.path + " " + p.query).casefold()
    counts = Counter(u)
    tokens = [len(t) for t in TOKENS.findall(u)]
    # No authoritative brand/TLD ownership table. F4 is only a proxy.
    values = [
        any(brand in sub for brand in others), any(brand in root for brand in others),
        bool(brands(root) & others), root in web.BRANDS and host.rsplit(".", 1)[-1] in web.RISK,
        any(b in tail for b in others), p.path.count("."),
        len(registered), len(u), ip_notation(host), registered in web.SHORT,
        sum(u.count(s) for s in SPECIAL),
        *(counts[s] for s in "@,$; &.=%_-?:"),
        p.path.count("/"), "*" in u, "|" in u, len(re.findall("https?://", u, re.I)) > 1,
        p.scheme == "https", len(parse_qsl(p.query, keep_blank_values=True)),
        sum("0" <= c <= "9" for c in u)/len(u), web.entropy(u),
        sum("0" <= c <= "9" for c in host)/len(host), "//" in u.split("://", 1)[1],
        "xn--" in host, u.lower().count("www"), u.lower().count("com"),
        bool(RISK.search(u)), p.port is not None,
        len(tokens), sum(tokens)/len(tokens), max(tokens), min(tokens), registered in web.FREE,
    ]
    return dict(zip(URL_IDS, values, strict=True))


def resolve(base, raw):
    try:
        return web.normalize(urljoin(base, raw.strip()))
    except (ValueError, UnicodeError):
        return None


def html_measures(u, host, html):
    tree = web.LexborHTMLParser(html)
    tag = tree.css_first("base[href]")
    base = (resolve(u, tag.attributes.get("href") or "") or (u, host))[0] if tag is not None else u
    own = web.domain(host)[0]
    root = own.split(".")[0]
    destinations = {}
    empty = same = 0
    script_external = favicon_external = form_external = False
    socials = set()
    for n in tree.css("[href],[src],form[action]"):
        a = n.attributes
        for key in ("href", "src", "action"):
            if key not in a or (key == "action" and n.tag != "form"):
                continue
            raw = (a[key] or "").strip()
            if raw == "#":
                same += 1
                continue
            if raw.casefold() in ("", "null", "javascript:void(0)", "javascript:void(0);"):
                empty += 1
                continue
            dest = resolve(base, raw)
            if not dest:
                continue
            path, h = dest
            reg = web.domain(h)[0]
            destinations[path] = reg
            script_external |= n.tag == "script" and key == "src" and host != h
            form_external |= n.tag == "form" and key == "action" and host != h
            favicon_external |= (n.tag == "link" and key == "href" and
                                 "icon" in (a.get("rel") or "").lower().split() and h != host)
            if n.tag == "a" and key == "href" and reg in SOCIAL:
                socials.add(path.casefold())
    total = len(destinations)
    ext = sum(v != own for v in destinations.values())
    hidden = any(re.search(r"(?:display:none|visibility:hidden)", re.sub(r"\s+", "", (n.attributes.get("style") or "").lower()))
                 or set((n.attributes.get("class") or "").lower().split()) & {"hidden", "hide", "invisible"}
                 for n in tree.css("[style],[class]"))
    handlers = tree.css_first("a[onclick],button[onclick],a[onmouseover],button[onmouseover]") is not None
    title = " ".join(n.text(separator=" ", strip=True) for n in tree.css("title")).casefold().strip()
    forms, images = len(tree.css("form")), len(tree.css("img"))
    tree.strip_tags(["script","style","template","noscript"])

    def mismatch(selector):
        nodes = tree.css(selector)
        return bool(nodes) and all(root not in n.text(separator=" ",strip=True).casefold() for n in nodes)

    text = tree.text(separator=" ",strip=True).casefold()
    marks = list(re.finditer("[©™®]", text))
    copyright_mismatch = bool(marks) and all(
        root not in text[max(0, m.start()-80):m.end()+80] for m in marks)
    values = [
        forms, images, total, ext, total-ext, empty+same, same, empty, empty/ext if ext else 0,
        any(RISK.search(x) for x in destinations), any(reg in web.SHORT for reg in destinations.values()),
        hidden, script_external, bool(JS.search(html)), mismatch("footer"), mismatch("header"),
        copyright_mismatch, bool(socials) and all(root not in s for s in socials), favicon_external,
        title in {"", "index", "home", "page"}, root not in title, handlers, form_external,
    ]
    return dict(zip(HTML_IDS, values, strict=True))


def measure(url, html=None):
    """Return fields keyed by F ID. Absent markup has no HTML coordinates."""
    u, host = web.normalize(url)
    fields = url_measures(u, host)
    if html and html.strip():
        fields.update(html_measures(u, host, html))
    return fields
