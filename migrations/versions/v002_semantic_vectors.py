"""Add model-scoped 384-dim semantic vector table for PostgreSQL/pgvector."""

import sqlalchemy as sa
from alembic import op

revision = "v002"
down_revision = "v001"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    if bind.dialect.name != "postgresql":
        return
    op.execute(sa.text("CREATE EXTENSION IF NOT EXISTS vector"))
    op.execute(
        sa.text(
            """
            CREATE TABLE IF NOT EXISTS semantic_knowledge_vectors (
                id text NOT NULL,
                model text NOT NULL,
                kind text NOT NULL,
                embedding vector(384) NOT NULL,
                PRIMARY KEY (id, model)
            )
            """
        )
    )


def downgrade():
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.execute(sa.text("DROP TABLE IF EXISTS semantic_knowledge_vectors"))
