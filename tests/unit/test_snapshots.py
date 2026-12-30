"""Snapshot boundaries, frozen feature parity and local-only retention."""

from contextlib import contextmanager
from hashlib import sha256
import os
from pathlib import Path
import socket
import time
from uuid import uuid4

import psycopg
from psycopg import sql
import pytest

from phisinglenai.features import web
from phisinglenai.features.extractor import snapshot_features
from phisinglenai.features.schema import HTML_LIMIT
from phisinglenai.persistence import Database
from phisinglenai.snapshots.cleanup import main, purge_expired, purge_orphans
from phisinglenai.snapshots.normalizer import normalize
from phisinglenai.snapshots.parser import PARSER_VERSION, parse
from phisinglenai.snapshots.storage import PrivateStore, lock_snapshot
from tests.integration.test_database import disposable_database, upgrade


@pytest.mark.parametrize("url,host,domain", [
    ("HTTPS://Sub.Example.CO.UK.:8443/abc?ref=123#frag", "sub.example.co.uk", "example.co.uk"),
    ("https://shop.đăngký.com.vn", "shop.xn--ngk-noa0a7f.com.vn", "xn--ngk-noa0a7f.com.vn"),
    ("http://192.0.2.1:80", "192.0.2.1", "192.0.2.1"),
    ("https://[2001:db8::1]:443/p", "2001:db8::1", "2001:db8::1"),
])
def test_frozen_url_parity(url, host, domain):
    result = normalize(url)
    assert (result.hostname, result.domain) == (host, domain)
    assert result.canonical == web.normalize(url)[0]
    assert web.url_features(result.canonical) == web.url_features(url)
    assert normalize(result.canonical) == result
    assert "#" not in result.canonical
    assert url.split("://")[1].split("/")[0].isascii() or "xn--" in result.hostname


@pytest.mark.parametrize("url", [
    "", "https://", "file:///data", "http://user:secret@host.example",
    "https://@host.example", "https://host.example:65536", "https://host.example:",
    "https://host.example:0", "https://a..example", "https://bad%40host",
    "https://bad\\host.example", "https://bad\r\nhost.example", "http://bad host",
    "https://[2001:db8::1]extra", "https://[fe80::1%25eth0]", "https://xn--.example",
    "https://faß.example", "https://127.1", "http://a.example/secret%ZZ",
    "https://a.example/\ud800", "https://a.example/" + "a" * 16384,
])
def test_invalid_input_never_reflected(url):
    with pytest.raises(ValueError, match="^INVALID_URL$"):
        normalize(url)


def test_private_fields_and_no_external_io(monkeypatch):
    def fail(*args, **kwargs):
        pytest.fail("Unexpected network access")

    monkeypatch.setattr(socket, "getaddrinfo", fail)
    monkeypatch.setattr(socket.socket, "connect", fail)
    url = normalize("https://shop.example:9443/private?token=secret#password")
    assert url.display == "https://shop.example:9443"
    assert url.canonical.endswith("/private?token=secret")
    assert "secret" not in repr(url) and "private" not in repr(url)
    html = ('<title>secret</title><script src="https://external.example/s.js"></script>'
            '<iframe src="https://external.example"></iframe><p>Hello</p>')
    parsed = parse(html)
    assert parsed.reason == "HTML_OK" and parsed.dom and parsed.text
    assert parsed.html == html and "secret" not in repr(parsed)
    assert "psl-" in PARSER_VERSION
    assert len(snapshot_features(url.canonical, parsed.html)[0]) == 62


@pytest.mark.parametrize("html,reason", [
    (None, "URL_ONLY"), ("", "HTML_EMPTY"), (" \n ", "HTML_EMPTY"),
    ("<p>\x00</p>", "HTML_INVALID"), ("\udfff", "HTML_INVALID"),
    ("é" * (HTML_LIMIT // 2) + "x", "HTML_TOO_LARGE"),
])
def test_fallback_discards_html(html, reason):
    parsed = parse(html)
    assert parsed.reason == reason
    assert not parsed.dom and not parsed.text and parsed.html is None
    assert len(snapshot_features("https://example.org", parsed.html)[0]) == 28


@pytest.mark.parametrize("html", [
    '<html><head><title>Example</title></head><body><main><p>News</p><a href="/">Home</a></main><footer>Example</footer></body></html>',
    '<div><!-- comment --><a href="/">Home</a></div>',
    '<nav><a href="#intro">Intro</a><a href="/">Home</a></nav>',
    '<a class="home" href="&#47;">Home</a>',
    "ordinary text", "<p>Chính sách bảo mật</p>", "<div><b>Chào</b></div>",
    "<html><head><title>Example</title></head><body><p>News</p></body></html>",
    "<p>Chào" + " " * 4096, "<!-- <form> -->", "<div></div>",
])
def test_sparse_text_preserved_but_ineligible_for_b3(html):
    parsed = parse(html)
    assert parsed.reason == "HTML_INSUFFICIENT" and parsed.dom and parsed.html == html


@pytest.mark.parametrize("html", [
    "<form></form>", '<input type="password">', "<iframe></iframe>", "<script></script>",
    '<meta http-equiv="refresh">', '<a href="/help">Guide</a>', "<img src=x>",
    '<a href="//other.example">Go</a>', '<a href="https://other.example/">Go</a>',
    '<a href="/?next=1">More</a>', '<a href="/" download>Get</a>',
    '<a href="/" ping="/event">Go</a>', '<a href="#" onclick="return false">Go</a>',
    '<base href="https://other.example"><a href="/">Home</a>',
    '<a href="/">Verify OTP</a>', '<p>Khóa tài khoản</p>', '<title>PayPal</title>',
    '<p onclick="return false">Test</p>', "<p>Section</p>" * 7,
])
def test_structured_or_active_html_still_eligible_for_b3(html):
    assert parse(html).reason == "HTML_OK"


def test_static_text_and_exact_utf8_boundary():
    parsed = parse("<script>alert(1)</script><style>p{}</style><template>hidden</template>")
    assert parsed.dom and not parsed.text
    boundary = "é" * (HTML_LIMIT // 2)
    assert parse(boundary).html == boundary


def test_immutable_bounded_private_objects(tmp_path):
    with pytest.raises(ValueError, match="absolute"):
        PrivateStore(Path("relative"))
    store = PrivateStore(tmp_path / "private")
    key = uuid4()
    payload = b"<p>private</p>"
    digest = sha256(payload).hexdigest()
    ref = store.put(key, payload)
    assert ref == store.ref_for(key)
    assert store.read(ref, digest) == payload
    if os.name == "posix":
        assert not (store.root / ref).stat().st_mode & 0o077
    with pytest.raises(FileExistsError):
        store.put(key, b"different")
    with pytest.raises(ValueError):
        store.put(uuid4(), b"x" * (HTML_LIMIT + 1))
    for malicious in ("../file", "v1/../file", str(tmp_path / "file"), "v1/" + "g" * 32):
        with pytest.raises(OSError):
            store.read(malicious, digest)
        with pytest.raises(OSError):
            store.delete(malicious)
    (store.root / ref).write_bytes(b"changed")
    with pytest.raises(OSError, match="integrity"):
        store.read(ref, digest)
    store.delete(ref)
    store.delete(ref)
    with pytest.raises(FileNotFoundError):
        store.read(ref, digest)


def test_store_rejects_aliased_files(tmp_path):
    store = PrivateStore(tmp_path / "private")
    ref = store.put(uuid4(), b"data")
    os.link(store.root / ref, tmp_path / "alias")
    with pytest.raises(OSError, match="Unsafe"):
        store.read(ref, sha256(b"data").hexdigest())
    with pytest.raises(OSError, match="Unsafe"):
        store.delete(ref)


def test_worker_does_not_borrow_service_credentials(monkeypatch):
    monkeypatch.delenv("SNAPSHOT_CLEANUP_DATABASE_URL", raising=False)
    monkeypatch.setenv("DATABASE_URL", "not-used")
    monkeypatch.setattr("sys.argv", ["cleanup"])
    with pytest.raises(SystemExit) as result:
        main()
    assert result.value.code == 2


def test_expiry_and_orphan_races_with_dedicated_role(tmp_path):
    cluster = os.getenv("CONTEXT_TEST_DSN")
    if not cluster:
        pytest.skip("Use a disposable PostgreSQL cluster for the snapshot worker")
    role = sql.Identifier("cleanup_" + uuid4().hex)
    with psycopg.connect(cluster, autocommit=True) as admin:
        admin.execute(sql.SQL("CREATE ROLE {} NOLOGIN").format(role))
        try:
            with disposable_database(cluster) as dsn:
                upgrade(dsn, "0004")
                with psycopg.connect(dsn) as conn:
                    conn.execute(sql.SQL("GRANT USAGE ON SCHEMA app TO {}").format(role))
                    conn.execute(sql.SQL(
                        "GRANT SELECT (id, expires_at, object_uri), UPDATE (object_uri) "
                        "ON app.snapshot TO {}"
                    ).format(role))

                class Worker(Database):
                    @contextmanager
                    def connect(self):
                        with super().connect() as conn:
                            conn.execute(sql.SQL("SET LOCAL ROLE {}").format(role))
                            yield conn

                worker = Worker(dsn)
                try:
                    check_cleanup(PrivateStore(tmp_path / "private"), dsn, worker)
                finally:
                    worker.close()
        finally:
            admin.execute(sql.SQL("DROP ROLE {}").format(role))


def check_cleanup(store, dsn, worker):
    expired, live, pending, orphan, recent = [uuid4() for _ in range(5)]
    refs = {key: store.put(key, b"example") for key in (expired, live, pending, orphan, recent)}
    old = time.time() - 7200
    for key in (expired, live, pending, orphan):
        os.utime(store.root / refs[key], (old, old))
    with psycopg.connect(dsn) as conn:
        owner = uuid4()
        conn.execute("INSERT INTO app.principal(id,subject) VALUES (%s,'example')", (owner,))
        for key, days in ((expired, -1), (live, 1)):
            conn.execute(
                """INSERT INTO app.snapshot VALUES (
                    %s, %s,'https://example.org','example.org',repeat('a',64),repeat('b',64),%s,
                    now()-interval '2 days',now()+%s*interval '1 day','{}','fixture')""",
                (key, owner, refs[key], days),
            )
    with worker.connect() as conn:
        with pytest.raises(psycopg.errors.RaiseException), conn.transaction():
            conn.execute("UPDATE app.snapshot SET object_uri=NULL WHERE id=%s", (live,))
        with pytest.raises(psycopg.errors.InsufficientPrivilege), conn.transaction():
            conn.execute("SELECT owner_id FROM app.snapshot")
    with psycopg.connect(dsn) as writer:
        lock_snapshot(writer, pending)
        writer.execute("SELECT id FROM app.snapshot WHERE id=%s FOR UPDATE", (expired,))
        assert purge_expired(worker, store) == 0
        assert purge_orphans(worker, store, lease_seconds=4000) == 0
        assert purge_orphans(worker, store) == 1
        assert not (store.root / refs[orphan]).exists()
        assert (store.root / refs[pending]).exists()
    assert purge_expired(worker, store) == 1
    assert purge_expired(worker, store) == 0
    assert purge_orphans(worker, store) == 1
    with worker.connect() as conn:
        assert dict(conn.execute("SELECT id, object_uri FROM app.snapshot")) == {
            expired: None, live: refs[live]
        }
    for key in (expired, pending):
        assert not (store.root / refs[key]).exists()
    for key in (live, recent):
        assert (store.root / refs[key]).exists()
