"""Seal the validated XAI proof in the same immutable row as the score identity."""
from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = depends_on = None


def upgrade():
    # Existing rows retain NULL. Never reconstruct historical proofs with new models.
    op.execute("""
        ALTER TABLE app.assessment_manifest ADD COLUMN xai jsonb
        CHECK (xai IS NULL OR (jsonb_typeof(xai)='object' AND (
            (xai ? 'xai_unavailable' AND NOT xai ? 'attribution')
            OR (xai ?& ARRAY['xai','attribution','components','intercept','slope']
                AND NOT xai ? 'xai_unavailable'
                AND jsonb_typeof(xai->'attribution')='array'
                AND jsonb_array_length(xai->'attribution') <= 5)
        )))
    """)


def downgrade():
    raise RuntimeError("Restore a verified backup to preserve frozen explanations.")
