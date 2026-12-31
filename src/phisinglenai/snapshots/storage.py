"""Private, immutable snapshot files on a service-owned local filesystem."""

from collections.abc import Iterator
from hashlib import sha256
import os
from pathlib import Path
import re
import stat
from uuid import UUID

import psycopg

from phisinglenai.features.schema import HTML_LIMIT


def _lock_key(snapshot_id: UUID) -> int:
    # Advisory locks are database-local. Never derive them from URL or HTML.
    return int.from_bytes(snapshot_id.bytes[:8], "big", signed=True)


def lock_snapshot(conn: psycopg.Connection, snapshot_id: UUID) -> None:
    """Hold through INSERT and commit. Re-read any file staged before taking the lock."""
    if conn.autocommit and conn.info.transaction_status == psycopg.pq.TransactionStatus.IDLE:
        raise RuntimeError("Snapshot publication requires an open transaction")
    conn.execute("SELECT pg_advisory_xact_lock(%s)", (_lock_key(snapshot_id),))


def _regular(info: os.stat_result) -> bool:
    return (stat.S_ISREG(info.st_mode) and info.st_nlink == 1
            and not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


class PrivateStore:
    """The root must be private to the API and cleanup worker, outside the web root."""

    def __init__(self, root: Path):
        self.root = Path(root)
        if not self.root.is_absolute():
            raise ValueError("Expected an absolute snapshot root")
        self._data = self.root / "v1"
        for path in (self.root, self._data):
            path.mkdir(mode=0o700, parents=True, exist_ok=True)
            self._check_directory(path)

    @staticmethod
    def _check_directory(path: Path) -> None:
        info = path.lstat()
        if not stat.S_ISDIR(info.st_mode) or path.is_junction():
            raise OSError("Unsafe snapshot directory")
        if os.name == "posix" and (info.st_uid != os.geteuid() or info.st_mode & 0o077):
            raise PermissionError("Snapshot directory must be private to the service account")

    @staticmethod
    def ref_for(snapshot_id: UUID) -> str:
        return "v1/" + snapshot_id.hex

    def _path(self, ref: str) -> Path:
        if not isinstance(ref, str) or not re.fullmatch(r"v1/[a-f0-9]{32}", ref):
            raise OSError("Invalid snapshot reference")
        self._check_directory(self.root)
        self._check_directory(self._data)
        return self.root / ref

    def put(self, snapshot_id: UUID, content: bytes) -> str:
        if not isinstance(content, bytes) or not 0 < len(content) <= HTML_LIMIT:
            raise ValueError("Invalid snapshot content")
        ref = self.ref_for(snapshot_id)
        path = self._path(ref)
        # The caller only publishes a reference after fsync. Never replace a
        # previous snapshot, even on a retry with identical bytes.
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)
        try:
            with os.fdopen(fd, "wb") as target:
                target.write(content)
                target.flush()
                os.fsync(target.fileno())
        except OSError:
            path.unlink(missing_ok=True)
            raise
        return ref

    def read(self, ref: str, digest: str) -> bytes:
        path = self._path(ref)
        if not _regular(path.lstat()):
            raise OSError("Unsafe snapshot object")
        flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
        with os.fdopen(os.open(path, flags), "rb") as source:
            if not _regular(os.fstat(source.fileno())):
                raise OSError("Unsafe snapshot object")
            content = source.read(HTML_LIMIT + 1)
        if not 0 < len(content) <= HTML_LIMIT or sha256(content).hexdigest() != digest:
            raise OSError("Snapshot integrity check failed")
        return content

    def delete(self, ref: str) -> None:
        path = self._path(ref)
        try:
            if not _regular(path.lstat()):
                raise OSError("Unsafe snapshot object")
            path.unlink()
        except FileNotFoundError:
            pass  # A previous cleanup may have crashed before committing the row.

    def is_older(self, snapshot_id: UUID, cutoff: float) -> bool:
        try:
            info = self._path(self.ref_for(snapshot_id)).lstat()
        except FileNotFoundError:
            return False
        return _regular(info) and info.st_mtime < cutoff

    def older_than(self, cutoff: float) -> Iterator[UUID]:
        self._check_directory(self.root)
        self._check_directory(self._data)
        with os.scandir(self._data) as entries:
            for entry in entries:
                if re.fullmatch(r"[a-f0-9]{32}", entry.name):
                    key = UUID(hex=entry.name)
                    if self.is_older(key, cutoff):
                        yield key
