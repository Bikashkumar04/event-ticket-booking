"""Create events and their search index."""
from alembic import op
import sqlalchemy as sa

revision = "0002"
down_revision = "0001"


def upgrade():
    op.create_table(
        "events",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("code", sa.String(40), nullable=False),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("venue", sa.String(160), nullable=False),
        sa.Column("category", sa.String(80), nullable=False),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ticket_price", sa.Numeric(12, 2), nullable=False),
        sa.Column("seats_available", sa.BigInteger(), nullable=False),
        sa.UniqueConstraint("code", name="uq_events_code"),
        sa.CheckConstraint("ticket_price >= 0", name="ck_events_price"),
        sa.CheckConstraint("seats_available >= 0", name="ck_events_seats"),
    )
    op.create_index("ix_events_starts_at", "events", ["starts_at"])


def downgrade():
    op.drop_table("events")
