from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.event import Event
from app.schemas.events import EventCreate, EventFilters, EventUpdate
from app.services.problems import DomainError


def list_events(db: Session, filters: EventFilters | None = None, *, upcoming: bool = True):
    query = select(Event).order_by(Event.starts_at, Event.id)
    if upcoming:
        query = query.where(Event.starts_at > datetime.now(UTC))
    if filters is not None:
        if filters.name:
            query = query.where(Event.name.icontains(filters.name, autoescape=True))
        if filters.venue:
            query = query.where(Event.venue.icontains(filters.venue, autoescape=True))
        if filters.category:
            query = query.where(func.lower(Event.category) == filters.category.lower())
        if filters.date_from is not None:
            query = query.where(Event.starts_at >= filters.date_from)
        if filters.date_to is not None:
            query = query.where(Event.starts_at <= filters.date_to)
        if filters.min_price is not None:
            query = query.where(Event.ticket_price >= filters.min_price)
        if filters.max_price is not None:
            query = query.where(Event.ticket_price <= filters.max_price)
    return db.scalars(query).all()


def lock_event(db: Session, event_id: UUID) -> Event:
    event = db.scalar(select(Event).where(Event.id == event_id).with_for_update())
    if event is None:
        raise DomainError(404, "Event not found")
    return event


def save_event(db: Session, payload: EventCreate | EventUpdate, event_id: UUID | None = None) -> Event:
    event = lock_event(db, event_id) if event_id is not None else Event()
    values = payload.model_dump(exclude_none=True)
    values["code"] = values["code"].upper()
    for field, value in values.items():
        setattr(event, field, value)
    db.add(event)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        if error.orig.diag.constraint_name == "uq_events_code":
            raise DomainError(409, "An event already uses this code") from error
        raise
    db.refresh(event)
    return event


def delete_event(db: Session, event_id: UUID) -> None:
    db.delete(lock_event(db, event_id))
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        if error.orig.diag.constraint_name == "fk_bookings_event":
            raise DomainError(409, "Events with booking history cannot be deleted") from error
        raise


def add_seats(db: Session, event_id: UUID, seats: int) -> Event:
    event = lock_event(db, event_id)
    event.seats_available += seats
    db.commit()
    return event
