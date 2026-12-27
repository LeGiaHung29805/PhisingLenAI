"""Apply the handover SQL inside Alembic's transaction, including the revision stamp."""

from hashlib import sha256
from pathlib import Path

from alembic import op

ROOT = Path(__file__).resolve().parents[1]


def apply_baseline(path: str, digest: str) -> None:
    # Normalize CRLF on Windows. Never split on semicolons inside PL/pgSQL.
    source = (ROOT / path).read_text(encoding="utf-8")
    if sha256(source.encode("utf-8")).hexdigest() != digest:
        raise RuntimeError(f"Baseline changed: {path}. Restore it and add a new revision.")
    _, start, body = source.partition("\nBEGIN;\n")
    if not start or not body.rstrip().endswith("\nCOMMIT;"):
        raise RuntimeError(f"Unexpected transaction markers in {path}")
    op.get_bind().exec_driver_sql(
        body.rstrip().removesuffix("\nCOMMIT;"), execution_options={"no_parameters": True}
    )
