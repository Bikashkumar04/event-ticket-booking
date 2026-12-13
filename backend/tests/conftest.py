from datetime import UTC, datetime, timedelta

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.core.config import Settings
from app.main import create_app


@pytest.fixture(scope="session")
def app(monkeypatch_session):
    from os import environ

    from dotenv import load_dotenv

    load_dotenv()
    url = environ["TEST_DATABASE_URL"]
    from sqlalchemy.engine import make_url
    parsed = make_url(url)
    assert parsed.get_backend_name() == "postgresql" and parsed.database.endswith("_test")
    secret = "test-secret-" * 4
    with monkeypatch_session.context() as patch:
        patch.setenv("DATABASE_URL", url)
        patch.setenv("JWT_SECRET", secret)
        command.upgrade(Config("alembic.ini"), "head")
    return create_app(Settings(database_url=url, jwt_secret=secret))


@pytest.fixture(scope="session")
def monkeypatch_session():
    return pytest.MonkeyPatch()


@pytest.fixture
def client(app):
    with app.state.session_factory.begin() as session:
        session.execute(text("TRUNCATE users, events CASCADE"))
    with TestClient(app) as client:
        yield client


def account(client, email="buyer@example.com"):
    response = client.post("/api/auth/register", json={
        "name": "Test User", "email": email, "password": "strong-password",
    })
    assert response.status_code == 201, response.text
    return login(client, email)


def login(client, email):
    response = client.post("/api/auth/login", json={
        "email": email, "password": "strong-password",
    })
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture
def buyer(client):
    return account(client)


@pytest.fixture
def admin(client, app):
    headers = account(client, "admin@example.com")
    with app.state.session_factory.begin() as session:
        session.execute(text("UPDATE users SET role = 'admin' WHERE email = 'admin@example.com'"))
    return headers


@pytest.fixture
def event_payload():
    return {
        "code": "JAZZ-1", "name": "Late Night Jazz", "venue": "Blue Hall",
        "category": "concert", "starts_at": (datetime.now(UTC) + timedelta(days=2)).isoformat(),
        "ticket_price": "12.35", "seats_available": 5,
    }


@pytest.fixture
def event(client, admin, event_payload):
    response = client.post("/api/events", json=event_payload, headers=admin)
    assert response.status_code == 201, response.text
    return response.json()

