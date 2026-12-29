"""The editorial worker hashes a bounded, single response. No live network."""

import socket
from email.message import Message
from hashlib import sha256
from io import BytesIO

import pytest

from phisinglenai.knowledge.collection import fetch_digest
from phisinglenai.knowledge.fetch_digest import BOUND, fetch, read_digest


def test_deny_unlisted_protocol_or_noncanonical_host_before_io(monkeypatch):
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **k: pytest.fail("DNS"))
    for url in (
        "http://reference.example/",
        "https://reference.example/?x=1",
        "https://127.0.0.1/",
        "https://u@reference.example/",
        "https://reference.example:443/",
        "https://localhost/",
    ):
        assert fetch(url) == "POLICY"
    assert fetch_digest("http://reference.example/") == (None, "POLICY")


def test_any_nonpublic_answer_blocks_entire_resolution(monkeypatch):
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **k: [(2, 1, 6, "", ("127.0.0.1", 443))])
    monkeypatch.setattr(socket, "socket", lambda *a, **k: pytest.fail("connect"))
    assert fetch("https://reference.example/") == "POLICY"


def test_digest_redirect_type_size_truncation_and_retry():
    def response(data=b"example", code=200, kind="text/plain", size=None, encoding="identity"):
        stream = BytesIO(data)
        stream.status = code
        stream.headers = Message()
        stream.headers["Content-Type"] = kind
        stream.headers["Content-Encoding"] = encoding
        if size is not None:
            stream.headers["Content-Length"] = str(size)
        return read_digest(stream)

    assert response() == sha256(b"example").hexdigest()
    assert response(code=302) == "POLICY"
    assert response(code=429) == response(code=503) == "TRANSIENT"
    assert response(kind="application/octet-stream") == response(encoding="gzip") == "BAD_CONTENT"
    assert response(size=999) == response(b"") == response(b"a" * (BOUND + 1)) == "BAD_CONTENT"
