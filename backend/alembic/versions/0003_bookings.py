"""Persist bookings and preserve their event references."""
from alembic import op
import sqlalchemy as sa

revision = "0003"
down_revision = "0002"


def upgrade():
    op.create_table(
        "bookings",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("event_id", sa.Uuid(), nullable=False),
        sa.Column("tickets", sa.Integer(), nullable=False),
        sa.Column("total_price", sa.Numeric(22, 2), nullable=False),
        sa.Column("booked_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.String(10), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_bookings_user"),
        sa.ForeignKeyConstraint(["event_id"], ["events.id"], name="fk_bookings_event", ondelete="RESTRICT"),
        sa.CheckConstraint("tickets > 0", name="ck_bookings_tickets"),
        sa.CheckConstraint("total_price >= 0", name="ck_bookings_total"),
        sa.CheckConstraint("status IN ('confirmed', 'cancelled')", name="ck_bookings_status"),
    )
    op.create_index("ix_bookings_user_booked_at", "bookings", ["user_id", "booked_at"])
    op.create_index("ix_bookings_event_id", "bookings", ["event_id"])


def downgrade():
    op.drop_table("bookings")
