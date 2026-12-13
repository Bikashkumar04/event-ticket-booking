from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.booking import Booking
from app.services.events import lock_event
from app.services.problems import DomainError


def book_tickets(db: Session, event_id: UUID, user_id: UUID, tickets: int) -> Booking:
    event = lock_event(db, event_id)
    now = datetime.now(UTC)
    if event.starts_at <= now:
        raise DomainError(409, "This event has already started")
    if tickets > event.seats_available:
        raise DomainError(409, "Not enough seats are available")

    event.seats_available -= tickets
    booking = Booking(
        user_id=user_id, event=event, tickets=tickets,
        total_price=event.ticket_price * tickets, booked_at=now,
    )
    db.add(booking)
    db.commit()
    return booking


def list_bookings(db: Session, user_id: UUID):
    query = (
        select(Booking)
        .where(Booking.user_id == user_id)
        .options(joinedload(Booking.event))
        .order_by(Booking.booked_at.desc(), Booking.id)
    )
    return db.scalars(query).all()


def cancel_booking(db: Session, booking_id: UUID, user_id: UUID) -> Booking:
    # Lock the booking before reading its status so concurrent cancellations release seats once.
    booking = db.scalar(select(Booking).where(Booking.id == booking_id).with_for_update())
    if booking is None:
        raise DomainError(404, "Booking not found")
    if booking.user_id != user_id:
        raise DomainError(403, "Only the booking owner can cancel it")
    if booking.status == "cancelled":
        raise DomainError(409, "This booking is already cancelled")

    event = lock_event(db, booking.event_id)
    if event.starts_at <= datetime.now(UTC):
        raise DomainError(409, "This event has already started")

    booking.status = "cancelled"
    event.seats_available += booking.tickets
    db.commit()
    return booking
