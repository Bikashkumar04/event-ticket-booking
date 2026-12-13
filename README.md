# Gatherline · Event Ticket Booking

Gatherline is a ticket booking application built with FastAPI, SQLAlchemy, PostgreSQL, React and Tailwind CSS. Members can find upcoming events, reserve tickets and cancel bookings before an event starts. Administrators can manage events and add seats from the same interface.

![Event dashboard with filters, available tickets and a sold-out event](screenshots/events.png)

[Mobile dashboard](screenshots/events-mobile.png) · [My Bookings](screenshots/bookings.png) · [Admin dashboard](screenshots/admin.png)

## Run locally

Use Python 3.12 or newer, Node.js 22.12 or newer, and PostgreSQL. The included Compose file starts PostgreSQL 18 on port 5432.

From the repository root:

```sh
docker compose up -d postgres
docker compose exec postgres pg_isready -U kata -d events
docker compose exec postgres createdb -U kata events_test
```

Run `createdb` once, after PostgreSQL is ready. If you already run PostgreSQL locally, you can create `events` and `events_test` on that server and use its connection details instead.

### Backend

In the `backend/` directory:

```sh
python -m venv .venv
```

Activate the environment with `.\.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` in Bash. Then run:

```sh
python -m pip install -r requirements-dev.txt
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy `.env.example` to `.env` and set `JWT_SECRET` to the generated value. Set `DATABASE_URL` and `TEST_DATABASE_URL` to the connections for your development and test databases.

```sh
python -m alembic upgrade head
python -m app.create_admin --name "Event Admin" --email admin@example.com
python -m uvicorn app.main:create_app --factory --reload
```

The admin command prompts for a password interactively. The API listens at `http://127.0.0.1:8000` and interactive API documentation is available at `http://127.0.0.1:8000/docs`. Public registration always creates a standard user.

### Frontend

In another terminal, from `frontend/`:

```sh
npm ci
npm run dev
```

Open `http://localhost:5173`. Sign in with the administrator account to create an event or register a separate buyer account to test ticket booking. Vite proxies `/api` to the backend. Set `API_PROXY_TARGET` to use a different local API address. For deployments serving the API on another origin, set `VITE_API_URL` before building and match the origin with the backend's `FRONTEND_ORIGIN`.

## API

Send `Authorization: Bearer <token>` on protected requests. Registration takes `name`, `email` and `password`. Login takes `email` and `password` and returns an access token. Event and booking IDs are UUIDs.

| Access | Endpoint | Behavior |
| --- | --- | --- |
| Public | `POST /api/auth/register`, `POST /api/auth/login` | Create an account or sign in |
| Member | `GET /api/auth/me` | Get the current user |
| Member | `GET /api/events`, `GET /api/events/search` | Browse or search upcoming events |
| Admin | `GET /api/events/manage` | List all events, including past events |
| Admin | `POST /api/events`, `PUT /api/events/{id}`, `DELETE /api/events/{id}` | Manage event details |
| Admin | `POST /api/events/{id}/add-seats` | Add a positive whole number of seats via `{"seats": 50}` |
| Member | `POST /api/events/{id}/book` | Book a positive whole number of tickets via `{"tickets": 2}` |
| Member | `GET /api/bookings/me`, `POST /api/bookings/{id}/cancel` | View your bookings or cancel an eligible booking |

Event writes use `code`, `name`, `venue`, `category`, `starts_at` and `ticket_price`. Creation also requires `seats_available`. Send an ISO 8601 timestamp with an offset and a decimal price as a string, such as `"39.00"`. Updates preserve available seats when `seats_available` is omitted. The admin UI uses the dedicated add-seats action for inventory changes.

Search accepts `name`, `venue`, `category`, `date_from`, `date_to`, `min_price` and `max_price`. Filters combine with AND. Name and venue use case-insensitive substring matching, category uses case-insensitive equality, and range bounds are inclusive.

PostgreSQL enforces unique event codes. A booking and its seat deduction commit together, and the booking keeps the price paid even if the event price changes. PostgreSQL row locks serialize inventory changes and prevent double cancellation. The API returns timestamps in UTC and decimal prices in Indian rupees as strings. The frontend displays prices with the ₹ symbol and dates in the browser's time zone. Events with confirmed or cancelled bookings cannot be deleted because the event is part of their booking history.

## Tests

From `backend/`, run `python -m pytest -q`. The suite applies Alembic migrations and resets application data between tests, so point `TEST_DATABASE_URL` at a dedicated PostgreSQL database whose name ends in `_test`.

For browser testing, start the API with a disposable database and create a test administrator. Set `E2E_ADMIN_EMAIL` and `E2E_ADMIN_PASSWORD` in the frontend terminal to that account's credentials. In PowerShell, use `$env:E2E_ADMIN_EMAIL = 'admin@example.com'` and set the password variable the same way.

From `frontend/`:

```sh
npx playwright install chromium
npm run test:e2e
npm run build
```

Playwright starts Vite when necessary. Set `E2E_PORT` to use a different frontend port, or `BROWSER_CHANNEL=chrome` to use an installed Chrome browser. Set `CAPTURE_SCREENSHOTS=1` with a fresh database to seed screenshot fixtures and save the screenshots. The browser test creates an event, edits it, adds seats, deletes a separate event, then registers a buyer and verifies search, booking, cancellation and mobile layout.

See the [test report](reports/test-report.md) for the recorded results and individual test cases. Git history shows the observed Red and Green checkpoints for authentication, events, and bookings.

## My AI Usage

OpenAI Codex assisted with implementing this project. It translated the assessment requirements into PostgreSQL integration tests, then added the FastAPI routes, validation, migrations, and services in response to those tests. It also built the React and Tailwind interface, automated the browser workflow with Playwright, and recorded the screenshots and verification results.

The AI-assisted workflow made it practical to exercise permissions, decimal price snapshots, and concurrent seat allocation early. The main review work was checking whether the tests represented the actual rules, such as whether a failed request leaves inventory intact and whether a second cancellation can restore seats again. Tests against PostgreSQL and the running browser exposed behavior that code inspection alone would miss.

AI-assisted commits include a ChatGPT co-author trailer. See [prompts/](prompts/) for the conversation materials and submission status.
