from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.event import Event


class Booking(Base):
    __tablename__ = "bookings"
    __table_args__ = (
        CheckConstraint("tickets > 0", name="ck_bookings_tickets"),
        CheckConstraint("total_price >= 0", name="ck_bookings_total"),
        CheckConstraint("status IN ('confirmed', 'cancelled')", name="ck_bookings_status"),
        Index("ix_bookings_user_booked_at", "user_id", "booked_at"),
        Index("ix_bookings_event_id", "event_id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", name="fk_bookings_user"))
    event_id: Mapped[UUID] = mapped_column(ForeignKey("events.id", name="fk_bookings_event", ondelete="RESTRICT"))
    tickets: Mapped[int]
    total_price: Mapped[Decimal] = mapped_column(Numeric(22, 2))
    booked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(10), default="confirmed")

    event: Mapped[Event] = relationship()
