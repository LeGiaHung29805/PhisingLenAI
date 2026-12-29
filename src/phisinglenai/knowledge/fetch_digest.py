"""Stdlib-only subprocess. Emit one digest or a closed error code and discard all bytes."""

import hashlib
import http.client
import ipaddress
import re
import socket
import ssl
import sys
from urllib.parse import urlsplit

BOUND = 2 * 1024 * 1024


def read_digest(response):
    if response.status in (408, 429) or 500 <= response.status < 600:
        return "TRANSIENT"
    if response.status != 200:
        return "POLICY"
    if (
        response.headers.get_content_type()
        not in {"text/html", "text/plain", "application/pdf", "application/json"}
        or response.headers.get("Content-Encoding", "identity").lower() != "identity"
    ):
        return "BAD_CONTENT"
    size = response.headers.get("Content-Length")
    if size is not None and (not re.fullmatch("[0-9]{1,10}", size) or not 0 < int(size) <= BOUND):
        return "BAD_CONTENT"
    data = response.read(BOUND + 1)
    if not data or len(data) > BOUND or (size is not None and len(data) != int(size)):
        return "BAD_CONTENT"
    return hashlib.sha256(data).hexdigest()


def fetch(uri):
    if not re.fullmatch(r"https://[a-z0-9.-]+(?:/[!-~]*)?", uri) or any(c in uri for c in "\\?#"):
        return "POLICY"
    url = urlsplit(uri)
    host = url.hostname
    if not host or "." not in host or host.endswith(".") or host.replace(".", "").isdigit():
        return "POLICY"
    endpoints = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    for *_, addr in endpoints:
        ip = ipaddress.ip_address(addr[0])
        if not ip.is_global or ip.is_multicast or ip.is_reserved or ip.is_loopback:
            return "POLICY"
    if not endpoints:
        return "TRANSIENT"
    family, kind, protocol, _, address = endpoints[0]
    # Connect to that exact address, keep the original host for SNI, validation and Host.
    context = ssl.create_default_context()
    with socket.socket(family, kind, protocol) as sock:
        sock.settimeout(5)
        sock.connect(address)
        with context.wrap_socket(sock, server_hostname=host) as tls:
            client = http.client.HTTPSConnection(host, timeout=5, context=context)
            client.sock = tls
            try:
                client.request(
                    "GET",
                    url.path or "/",
                    headers={"Connection": "close", "Accept-Encoding": "identity"},
                )
                with client.getresponse() as response:
                    return read_digest(response)
            finally:
                client.close()


if __name__ == "__main__":
    try:
        result = fetch(sys.stdin.buffer.read().decode("utf8"))
    except (ssl.SSLCertVerificationError, ValueError):
        result = "POLICY"
    except (OSError, http.client.HTTPException):
        result = "TRANSIENT"
    sys.stdout.write(result)
