"""Reproducible locations for the supported URL and DOM features."""
from urllib.parse import urlsplit

from selectolax.lexbor import LexborHTMLParser

from phisinglenai.evidence.snapshot import Snapshot
from phisinglenai.features.web import domain, normalize, resource_domain


def locator(feature, url, html):
    url, host = normalize(url)
    parts = urlsplit(url)
    own, subdomain, _ = domain(host)
    direct = {
        "url_length": ("url", len(url)),
        "hostname_length": ("url.hostname", len(host)),
        "path_length": ("url.path", len(parts.path)),
        "path_depth": ("url.path", parts.path.count("/")),
        "query_length": ("url.query", len(parts.query)),
        "subdomain_count": ("url.hostname", subdomain.count(".") + 1 if subdomain else 0),
        "is_https": ("url.scheme", int(parts.scheme == "https")),
        "html_byte_size": ("snapshot.html", len(html.encode())),
    }
    if feature in direct:
        return direct[feature]
    if feature in {"password_input_count", "otp_pin_input_count"}:
        # Use the same verified field locations as the M6 registry path.
        reading = Snapshot(url, html).locate(feature)
        return (reading.locator, reading.value) if reading else None
    selectors = {"external_link_ratio": ("a[href]", "href"),
                 "external_script_ratio": ("script[src]", "src"),
                 "external_img_ratio": ("img[src]", "src")}
    if feature in selectors:
        selector, attr = selectors[feature]
        nodes = LexborHTMLParser(html).css(selector)
        external = sum(resource_domain(n.attributes.get(attr) or "", own) not in ("", own)
                       for n in nodes)
        return selector, external / max(1, len(nodes))
    return None
