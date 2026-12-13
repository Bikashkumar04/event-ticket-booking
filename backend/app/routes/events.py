from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query

from app.routes.dependencies import AdminUser, CurrentUser, Database
from app.schemas.events import EventCreate, EventFilters, EventUpdate, EventView
from app.services.events import delete_event, list_events, save_event

router = APIRouter(prefix="/api/events", tags=["events"])


@router.post("", response_model=EventView, status_code=201)
def create(payload: EventCreate, db: Database, _admin: AdminUser):
    return save_event(db, payload)


@router.get("", response_model=list[EventView])
def upcoming(db: Database, _user: CurrentUser):
    return list_events(db)


@router.get("/search", response_model=list[EventView])
def search(filters: Annotated[EventFilters, Query()], db: Database, _user: CurrentUser):
    return list_events(db, filters)


@router.get("/manage", response_model=list[EventView])
def manage(db: Database, _admin: AdminUser):
    return list_events(db, upcoming=False)


@router.put("/{event_id}", response_model=EventView)
def update(event_id: UUID, payload: EventUpdate, db: Database, _admin: AdminUser):
    return save_event(db, payload, event_id)


@router.delete("/{event_id}", status_code=204)
def delete(event_id: UUID, db: Database, _admin: AdminUser):
    delete_event(db, event_id)
