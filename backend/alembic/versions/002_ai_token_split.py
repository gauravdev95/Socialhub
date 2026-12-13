"""Add prompt/completion token split to ai_generations (v0.3.0, OpenAI cost tracking).

Idempotent: migration 001 creates tables from the *current* models (so on a
fresh database these columns already exist); on databases created before
v0.3.0 they do not. Add each column only when it is missing.
"""
from alembic import op
import sqlalchemy as sa

revision = "002_ai_token_split"
down_revision = "001"
branch_labels = None
depends_on = None


def _columns():
    bind = op.get_bind()
    return {c["name"] for c in sa.inspect(bind).get_columns("ai_generations")}


def upgrade():
    existing = _columns()
    if "prompt_tokens" not in existing:
        op.add_column("ai_generations", sa.Column("prompt_tokens", sa.Integer(), nullable=True))
    if "completion_tokens" not in existing:
        op.add_column("ai_generations", sa.Column("completion_tokens", sa.Integer(), nullable=True))


def downgrade():
    existing = _columns()
    if "completion_tokens" in existing:
        op.drop_column("ai_generations", "completion_tokens")
    if "prompt_tokens" in existing:
        op.drop_column("ai_generations", "prompt_tokens")
