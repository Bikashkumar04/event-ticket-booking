from uuid import UUID

from fastapi import APIRouter

from app.routes.dependencies import AdminUser, CurrentUser, Database
from app.schemas.bookings import BookingCreate, BookingView, SeatAddition
from app.schemas.events import EventView
from app.services.bookings import book_tickets, cancel_booking, list_bookings
from app.services.events import add_seats

router = APIRouter(prefix="/api", tags=["bookings"])


@router.post("/events/{event_id}/book", response_model=BookingView, status_code=201)
def book(event_id: UUID, payload: BookingCreate, db: Database, user: CurrentUser):
    return book_tickets(db, event_id, user.id, payload.tickets)


@router.post("/events/{event_id}/add-seats", response_model=EventView)
def increase_capacity(event_id: UUID, payload: SeatAddition, db: Database, _admin: AdminUser):
    return add_seats(db, event_id, payload.seats)


@router.get("/bookings/me", response_model=list[BookingView])
def mine(db: Database, user: CurrentUser):
    return list_bookings(db, user.id)


@router.post("/bookings/{booking_id}/cancel", response_model=BookingView)
def cancel(booking_id: UUID, db: Database, user: CurrentUser):
    return cancel_booking(db, booking_id, user.id)
