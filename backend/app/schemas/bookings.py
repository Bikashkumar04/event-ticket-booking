from datetime import UTC, datetime
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_serializer

from app.schemas.events import EventView

Quantity = Annotated[int, Field(strict=True, ge=1, le=2147483647)]


class BookingCreate(BaseModel):
    tickets: Quantity


class SeatAddition(BaseModel):
    seats: Quantity


class BookingView(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    event: EventView
    tickets: int
    total_price: Decimal
    booked_at: datetime
    status: Literal["confirmed", "cancelled"]

    @field_serializer("booked_at")
    def serialize_booking_time(self, value: datetime) -> str:
        return value.astimezone(UTC).isoformat()
