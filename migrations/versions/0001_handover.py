"""Install the reviewed app and research schemas without development fixtures."""

from migrations.baseline import apply_baseline

revision = "0001"
down_revision = None


def upgrade() -> None:
    apply_baseline(
        "docs/specs/002-hax-postgresql-handover/database/001_schema.sql",
        "5dd3e817d7fcd10a1a48ae8ee8bfb1a0e4b55157df383837ed4ec9f0825331ad",
    )


def downgrade() -> None:
    raise RuntimeError("Cannot drop application data. Restore a verified backup to a new database.")
