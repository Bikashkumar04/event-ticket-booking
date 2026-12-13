# Test report

Recorded on 13 December 2026 from pytest and Playwright JUnit results.

| Check | Result |
| --- | --- |
| PostgreSQL integration | 19 passed |
| Chrome end-to-end | 1 passed |
| Frontend production build | Passed |
| Alembic migration and schema check | Passed |

The backend suite ran against a dedicated PostgreSQL 18 test database. The browser suite used Chrome and a running FastAPI application on a separate PostgreSQL database. It verified rupee prices on event cards and booking totals, and checked that the page fits a 390 px mobile viewport.

Pytest reported a deprecation warning from Starlette's use of the legacy HTTPX test transport.

## PostgreSQL integration

- `test_registration_login_and_identity`
- `test_registration_validation_does_not_echo_password`
- `test_booking_records_price_and_reduces_seats`
- `test_rejected_booking_preserves_seats[payload0-422]`
- `test_rejected_booking_preserves_seats[payload1-422]`
- `test_rejected_booking_preserves_seats[payload2-422]`
- `test_rejected_booking_preserves_seats[payload3-422]`
- `test_rejected_booking_preserves_seats[payload4-422]`
- `test_rejected_booking_preserves_seats[payload5-409]`
- `test_booking_race_does_not_oversell`
- `test_cancellation_and_adding_seats`
- `test_started_event_cannot_be_booked_or_cancelled`
- `test_create_update_and_delete_event`
- `test_search_filters[filters0]`
- `test_search_filters[filters1]`
- `test_search_filters[filters2]`
- `test_search_filters[filters3]`
- `test_search_filters[filters4]`
- `test_upcoming_events_and_invalid_input`

## Chrome end-to-end

- `administrator manages events and a buyer books and cancels tickets`
