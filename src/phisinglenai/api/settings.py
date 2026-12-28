"""Validated API configuration. Never put DSNs in logs or validation messages."""
import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit


@dataclass(frozen=True)
class Settings:
    env: str = "local"
    database_url: str = field(default="", repr=False)
    pool_size: int = 5
    pool_timeout: int = 2
    connect_timeout: int = 3
    issuer: str = ""
    audience: str = ""
    jwks_file: str = ""
    max_request_bytes: int = 4 * 1024 * 1024
    requests_per_minute: int = 60
    lease_seconds: int = 30
    ttl_hours: int = 24
    snapshot_root: str = field(default="", repr=False)
    html_retention_days: int = 7
    assessment_timeout_ms: int = 3000
    model_root: str = field(default="", repr=False)

    def __post_init__(self):
        if self.env not in {"test", "demo", "replay", "staging", "production", "local"}:
            raise ValueError("Invalid APP_ENV")
        if min(self.pool_size, self.pool_timeout, self.connect_timeout,
               self.requests_per_minute, self.lease_seconds, self.ttl_hours) <= 0:
            raise ValueError("Positive limits required")
        if not 0 < self.max_request_bytes <= 4 * 1024 * 1024:
            raise ValueError("Invalid MAX_REQUEST_BYTES")
        if self.snapshot_root:
            path = Path(self.snapshot_root)
            if (not path.is_absolute() or path.resolve().is_relative_to(Path(__file__).resolve().parents[3])):
                raise ValueError("SNAPSHOT_ROOT must be an absolute directory outside the repository")
        if self.model_root:
            root = Path(self.model_root)
            repo = Path(__file__).resolve().parents[3]
            stores = [repo]
            if self.snapshot_root:
                stores.append(Path(self.snapshot_root).resolve())
            if (not root.is_absolute() or root.is_symlink() or root.is_junction()
                    or any(root.resolve().is_relative_to(other) or other.is_relative_to(root.resolve())
                           for other in stores)):
                raise ValueError("MODEL_BUNDLE_ROOT must be a separate absolute directory")
        if not 1 <= self.html_retention_days <= 7:
            raise ValueError("Invalid HTML_RETENTION_DAYS")
        if not 100 <= self.assessment_timeout_ms <= 30000:
            raise ValueError("Invalid ASSESSMENT_TIMEOUT_MS")
        if self.lease_seconds >= self.ttl_hours * 3600:
            raise ValueError("Lease must expire before the key")
        if any((self.issuer, self.audience, self.jwks_file)):
            parsed = urlsplit(self.issuer)
            if (parsed.scheme != "https" or not parsed.hostname or parsed.username is not None
                    or parsed.query or parsed.fragment or not self.audience or not self.jwks_file):
                raise ValueError("Set HTTPS OIDC_ISSUER, OIDC_AUDIENCE and OIDC_JWKS_FILE together")

    @classmethod
    def load(cls, env: Mapping[str, str] | None = None):
        get = (os.environ if env is None else env).get
        return cls(
            env=get("APP_ENV", "local"),
            database_url=get("DATABASE_URL", ""),
            pool_size=int(get("DB_POOL_SIZE", "5")),
            pool_timeout=int(get("DB_POOL_TIMEOUT", "2")),
            connect_timeout=int(get("DB_CONNECT_TIMEOUT", "3")),
            issuer=get("OIDC_ISSUER", ""),
            audience=get("OIDC_AUDIENCE", ""),
            jwks_file=get("OIDC_JWKS_FILE", ""),
            max_request_bytes=int(get("MAX_REQUEST_BYTES", "4194304")),
            requests_per_minute=int(get("REQUESTS_PER_MINUTE", "60")),
            lease_seconds=int(get("IDEMPOTENCY_LEASE_SECONDS", "30")),
            ttl_hours=int(get("IDEMPOTENCY_TTL_HOURS", "24")),
            snapshot_root=get("SNAPSHOT_ROOT", ""),
            model_root=get("MODEL_BUNDLE_ROOT", ""),
            html_retention_days=int(get("HTML_RETENTION_DAYS", "7")),
            assessment_timeout_ms=int(get("ASSESSMENT_TIMEOUT_MS", "3000")),
        )
