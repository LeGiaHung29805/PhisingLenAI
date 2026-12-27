"""Validate the URL before calling the frozen, offline ML normalizer."""

from dataclasses import dataclass, field
from ipaddress import ip_address
import re
from urllib.parse import urlsplit

import idna

from phisinglenai.features.web import domain, normalize as feature_url


@dataclass(frozen=True, slots=True)
class NormalizedURL:
    canonical: str = field(repr=False)
    hostname: str
    display: str
    domain: str


def normalize(url: str) -> NormalizedURL:
    """Return a private feature input and a separate display origin, without any I/O."""
    try:
        # urlsplit silently strips tabs/newlines. Reject them before parsing.
        if (not isinstance(url, str) or len(url) > 16384
                or re.search(r"[\s\x00-\x1f\x7f-\x9f\\]", url)
                or re.search(r"%(?![0-9a-fA-F]{2})", url)):
            raise ValueError
        url.encode("utf-8", errors="strict")
        parts = urlsplit(url)
        if (parts.scheme not in {"http", "https"} or not parts.hostname
                or "@" in parts.netloc or "%" in parts.netloc
                or parts.netloc.endswith(":") or parts.port == 0):
            raise ValueError
        host = parts.hostname.removesuffix(".")
        if not host or host.endswith("."):
            raise ValueError
        if "[" in parts.netloc or "]" in parts.netloc:
            if not re.fullmatch(r"\[[0-9a-fA-F:.]+\](?::[0-9]+)?", parts.netloc):
                raise ValueError
            if ip_address(host).version != 6:
                raise ValueError
            expected = host
        else:
            expected = idna.encode(host, uts46=True, std3_rules=True).decode("ascii")
            if re.fullmatch(r"[0-9.]+", expected):
                ip_address(expected)
        canonical, hostname = feature_url(url)
        # A deviation character such as ß must not silently score a different domain.
        if hostname != expected or len(canonical) > 16384:
            raise ValueError
        origin = f"{parts.scheme}://{urlsplit(canonical).netloc}"
        return NormalizedURL(canonical, hostname, origin, domain(hostname)[0])
    except (ValueError, UnicodeError):
        raise ValueError("INVALID_URL") from None
