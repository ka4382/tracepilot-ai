"""Initial incident snapshot, checkpoint, and ordered event tables."""

import sqlalchemy as sa
from alembic import op

revision = "v001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # The first prototype used create_all with this exact schema. Adopt those tables.
    bind = op.get_bind()
    present = set(sa.inspect(bind).get_table_names())
    if "incidents" not in present:
        op.create_table(
            "incidents",
            sa.Column("id", sa.String(40), primary_key=True),
            sa.Column("created", sa.String(40), nullable=False),
            sa.Column("title", sa.Text, nullable=False),
            sa.Column("service", sa.String(40), nullable=False),
            sa.Column("payload", sa.JSON, nullable=False),
        )
        op.create_index("ix_incidents_created", "incidents", ["created"])
    if "investigations" not in present:
        op.create_table(
            "investigations",
            sa.Column("id", sa.String(40), primary_key=True),
            sa.Column(
                "incident_id",
                sa.String(40),
                sa.ForeignKey("incidents.id"),
                nullable=False,
                unique=True,
            ),
            sa.Column("status", sa.String(32), nullable=False),
            sa.Column("version", sa.Integer, nullable=False),
            sa.Column("state", sa.JSON, nullable=False),
            sa.Column("created", sa.String(40), nullable=False),
        )
        op.create_index("ix_investigations_status", "investigations", ["status"])
    if "events" not in present:
        op.create_table(
            "events",
            sa.Column(
                "run_id", sa.String(40), sa.ForeignKey("investigations.id"), primary_key=True
            ),
            sa.Column("seq", sa.Integer, primary_key=True),
            sa.Column("at", sa.String(40), nullable=False),
            sa.Column("step", sa.String(80), nullable=False),
            sa.Column("detail", sa.Text, nullable=False),
        )


def downgrade():
    op.drop_table("events")
    op.drop_table("investigations")
    op.drop_table("incidents")
