"""v4.1 static snapshot features. No network, scripting or external asset loads."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from ipaddress import ip_address
from math import log2
import re
from urllib.parse import urlsplit, urlunsplit

from rapidfuzz.distance.Levenshtein import distance
from selectolax.lexbor import LexborHTMLParser
import tldextract

PSL = tldextract.TLDExtract(cache_dir=None, suffix_list_urls=())
MAX_HTML = 5_000_000
BRANDS = ("google microsoft apple amazon paypal netflix facebook instagram adobe yahoo "
          "docusign dropbox linkedin outlook office365 chase wellsfargo bankofamerica "
          "vietcombank vietinbank techcombank bidv agribank mbbank vpbank acb momo zalopay").split()
BANKS = BRANDS[15:]
SHORT = set("bit.ly tinyurl.com t.co goo.gl cutt.ly is.gd rebrand.ly ow.ly buff.ly".split())
FREE = set("blogspot.com weebly.com firebaseapp.com github.io web.app pages.dev wixsite.com "
           "netlify.app vercel.app wordpress.com".split())
RISK = set("top xyz click tk vip icu".split())
SENSITIVE = re.compile(r"login|verify|otp|banking|secure|update", re.I)
NUMBERS = re.compile(r"\d+")
SPACES = re.compile(r"\s+")
INPUT = re.compile(r"otp|pin\b|cv[v2]|cvc|credit.?card|card.?num|cc-number|one-time-code|mã xác thực", re.I)
POLICY = re.compile(r"privacy|contact|terms|policy|liên hệ|điều khoản|bảo mật", re.I)
URGENT = re.compile(r"urgent|immediately|suspend|expire|24\s*h|khẩn cấp|khóa tài khoản|ngay lập tức", re.I)
REDIRECT = re.compile(r"(?:window|document)\.location(?:\.href)?\s*(?:=|\.replace\(|\.assign\()", re.I)
DISABLE = re.compile(r"on(?:contextmenu|copy|selectstart)\s*=\s*['\" ]*return false|user-select\s*:\s*none", re.I)
ASSETS = re.compile(r"data:image/[^;,\s]+;base64,", re.I)


@lru_cache(50000)
def domain(host):
    try:
        ip_address(host)
        return host, "", True
    except ValueError:
        p = PSL(host)
        return p.top_domain_under_public_suffix or host, p.subdomain, False


def normalize(url):
    if not url or len(url) > 16384:
        raise ValueError("Invalid URL")
    p = urlsplit(url.strip())
    if p.scheme not in ("http", "https") or not p.hostname:
        raise ValueError("Invalid protocol or hostname")
    host = p.hostname.rstrip(".").encode("idna").decode().lower()
    if not host or any(c.isspace() for c in host):
        raise ValueError("Invalid hostname")
    port = p.port
    netloc = f"[{host}]" if ":" in host else host
    if port is not None:
        netloc += f":{port}"
    if "@" in p.netloc:
        netloc = p.netloc.rsplit("@", 1)[0] + "@" + netloc
    return urlunsplit((p.scheme, netloc, p.path, p.query, "")), host


def entropy(s):
    return -sum(n / len(s) * log2(n / len(s)) for n in Counter(s).values())


def url_features(url):
    u, host = normalize(url)
    d, sub, ip = domain(host)
    p = urlsplit(u)
    tail = p.path + p.query
    return [
        len(u), len(host), len(d), len(p.path), len(p.query), p.path.count("/"),
        sub.count(".")+1 if sub else 0, sum("=" in x for x in p.query.split("&")),
        u.count("."), host.count("-"), int("@" in u), int("//" in p.path),
        (sub + p.path).count("_"), len(re.findall(r"%[0-9a-fA-F]{2}", u)),
        sum(c.isdigit() for c in host), sum(c.isdigit() for c in u)/len(u),
        sum(c.isupper() for c in tail)/max(len(tail), 1), entropy(u), entropy(host),
        int(ip), int("xn--" in host), int(p.scheme == "https"),
        int(p.port not in (None, 80, 443)), int(d in SHORT), int(d in FREE),
        int(host.rsplit(".", 1)[-1] in RISK), len(SENSITIVE.findall(u)),
        min(distance(host, b) for b in BRANDS),
    ]


def resource_domain(value, own):
    value = value.strip()
    if value.startswith("//") or value.lower().startswith(("http://", "https://")):
        try:
            h = urlsplit(value).hostname
            if h:
                return domain(h.rstrip(".").encode("idna").decode().lower())[0]
        except ValueError:
            pass
        return ""
    return "" if re.match(r"^[a-z][a-z0-9+.-]*:", value, re.I) else own


def fingerprint(tree, raw_hash):
    # Cluster substantial near-duplicates despite whitespace and changing numeric IDs.
    for tag in tree.css("script,style,noscript,template"):
        tag.decompose()
    text = SPACES.sub(" ", tree.text(separator=" ", strip=True)).strip().lower()
    stable = NUMBERS.sub("#", text)
    if len(stable) < 100 or len(set(stable.split())) < 10:
        return raw_hash, text
    return sha256(stable.encode()).hexdigest(), text


def html_features(html, host, size, tree):
    d, sub, _ = domain(host)
    dom = tree.css("*")
    forms = [n.attributes for n in tree.css("form")]
    inputs = [n.attributes for n in tree.css("input")]
    frames = [n.attributes for n in tree.css("iframe")]
    anchors = tree.css("a[href]")
    hrefs = [a.attributes.get("href") or "" for a in anchors]
    scripts = [n.attributes.get("src") or "" for n in tree.css("script[src]")]
    imgs = [n.attributes for n in tree.css("img")]
    icons = [n.attributes.get("href") or "" for n in tree.css("link[rel]")
             if "icon" in (n.attributes.get("rel") or "").lower()]
    actions = [resource_domain(f.get("action") or "", d) for f in forms]

    def external(links):
        return sum(resource_domain(x, d) not in ("", d) for x in links)/max(1, len(links))

    def hidden(f):
        return (any(f.get(k) in ("0", "0px") for k in ("width", "height"))
                or "display:none" in (f.get("style") or "").lower().replace(" ", ""))

    def text(selector):
        return " ".join(n.text(separator=" ", strip=True) for n in tree.css(selector)).lower()

    title, h1, footer = text("title"), text("h1"), text("footer")
    logo = " ".join((i.get("alt") or "")+" "+(i.get("title") or "") for i in imgs
                    if "logo" in str(i).lower()).lower()
    policy = any(POLICY.search(link+" "+node.text(strip=True))
                 for node, link in zip(anchors, hrefs))
    refresh = any((n.attributes.get("http-equiv") or "").lower() == "refresh"
                  for n in tree.css("meta[http-equiv]"))
    completeness = sum([bool(title), bool(tree.body), bool(tree.head),
                        "</html" in html.lower(), len(dom) >= 10])/5
    cluster, visible = fingerprint(tree, sha256(html.encode()).hexdigest())
    b = [
        size, len(dom), len(forms), sum((f.get("method") or "").lower()=="post" for f in forms),
        sum((f.get("type") or "").lower()=="password" for f in inputs),
        sum(bool(INPUT.search(" ".join(f.get(k) or "" for k in
            ("id", "name", "autocomplete", "placeholder", "aria-label")))) for f in inputs),
        sum((f.get("type") or "").lower()=="hidden" for f in inputs),
        int(any(a and (a != d or domain(a)[2]) for a in actions)),
        external(hrefs), external(scripts), external([i["src"] or "" for i in imgs if "src" in i]),
        sum(x.strip().lower() in ("", "#", "javascript:void(0)", "javascript:void(0);")
            for x in hrefs)/max(1,len(hrefs)), len(frames), sum(map(hidden,frames)),
        int(refresh), int(bool(REDIRECT.search(html))), int(not title), int(not icons),
        int(not policy), int(bool(DISABLE.search(html))),
        len(URGENT.findall(visible))/max(1,len(visible.split())),
        len(visible.encode())/size, len(ASSETS.findall(html)), completeness,
    ]
    claims = [title, h1, logo, footer]
    names = [set(x for x in BRANDS if x in item) for item in claims]
    claimed = set().union(*names)
    root = d.split(".")[0]
    c = [int(root in item) for item in names] + [
        int(d in actions), int(any(resource_domain(i, d)==d for i in icons)),
        int(bool(claimed.intersection(BANKS)) and d.split(".")[-1] in RISK),
        int(bool(re.search(r"chính phủ|ministry of|government", " ".join(claims)))
            and not host.endswith(".gov.vn")),
        int(any(x in sub and x not in d for x in BRANDS)),
        sum(x != root for x in claimed)/max(1,len(claimed)),
    ]
    return cluster, b+c


def extract(url, html, *, identity_only=False):
    u, host = normalize(url)
    own = domain(host)[0]
    raw = (html or "").encode()
    h = sha256(raw).hexdigest() if raw.strip() else ""
    cluster = h
    features = [] if identity_only else url_features(u)
    if h and len(raw) <= MAX_HTML:
        tree = LexborHTMLParser(html)
        if identity_only:
            cluster, _ = fingerprint(tree, h)
        else:
            cluster, bc = html_features(html, host, len(raw), tree)
            features += bc
    return own, sha256(u.encode()).hexdigest(), h, cluster, features
