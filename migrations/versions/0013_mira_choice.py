"""Retain a structured answer alongside its existing policy projection."""

from alembic import op

revision = "0013"
down_revision = "0012"
branch_labels = depends_on = None


def upgrade():
    op.execute("""
        ALTER TABLE app.answer_revision ADD COLUMN option_code varchar(40)
        CHECK (option_code ~ '^CTX_R0[1-7]_[A-Z_]+$')
    """)


def downgrade():
    op.execute("ALTER TABLE app.answer_revision DROP COLUMN option_code")
