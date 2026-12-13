from datetime import UTC, datetime
from decimal import Decimal
from typing import Annotated
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StringConstraints, field_serializer, model_validator

Price = Annotated[Decimal, Field(ge=0, max_digits=12, decimal_places=2)]
SeatCount = Annotated[int, Field(strict=True, ge=0, le=2147483647)]
EventCode = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=40, pattern=r"^[a-zA-Z0-9_-]+$")]
EventText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
Category = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]


class EventDetails(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: EventCode
    name: EventText
    venue: EventText
    category: Category
    starts_at: AwareDatetime
    ticket_price: Price


class EventCreate(EventDetails):
    seats_available: SeatCount


class EventUpdate(EventDetails):
    seats_available: SeatCount | None = None


class EventView(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    ticket_price: Decimal
    seats_available: int

    @field_serializer("starts_at")
    def serialize_start(self, value: datetime) -> str:
        return value.astimezone(UTC).isoformat()


class EventFilters(BaseModel):
    name: EventText | None = None
    venue: EventText | None = None
    category: Category | None = None
    date_from: AwareDatetime | None = None
    date_to: AwareDatetime | None = None
    min_price: Price | None = None
    max_price: Price | None = None

    @model_validator(mode="after")
    def validate_ranges(self):
        if self.date_from is not None and self.date_to is not None and self.date_from > self.date_to:
            raise ValueError("Start of date range must be on or before the end")
        if self.min_price is not None and self.max_price is not None and self.min_price > self.max_price:
            raise ValueError("Minimum price must be at most the maximum price")
        return self
