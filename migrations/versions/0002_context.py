"""Add the seven P0 tables and immutable key guards for runtime row locking."""

from alembic import op

from migrations.baseline import apply_baseline

revision = "0002"
down_revision = "0001"


def upgrade() -> None:
    apply_baseline(
        "src/phisinglenai/orchestrator/context.sql",
        "5e478b31e177ea3522128bf271289a7fd1e2e3080cf2c5f4f14aaa50ca912702",
    )
    # PostgreSQL requires UPDATE on at least one column to SELECT FOR SHARE.
    # Grant just this guarded column. Assessment already blocks every UPDATE.
    for table, key in (
        ("principal", "id"),
        ("role_grant", "principal_id"),
        ("knowledge_release", "id"),
        ("knowledge_item", "id"),
        ("context_code", "release_id"),
    ):
        op.execute(
            f"CREATE TRIGGER immutable_lock_key BEFORE UPDATE OF {key} ON app.{table} "
            "FOR EACH ROW EXECUTE FUNCTION app.block_mutation()"
        )


def downgrade() -> None:
    raise RuntimeError("Context history may be live. Restore a verified backup to a new database.")
