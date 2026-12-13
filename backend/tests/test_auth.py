def test_registration_login_and_identity(client):
    payload = {"name": "Asha", "email": "Asha@example.com", "password": "strong-password"}
    registration = client.post("/api/auth/register", json=payload)
    assert registration.status_code == 201
    assert registration.json()["email"] == "asha@example.com"
    assert registration.json()["role"] == "user"
    assert "password_hash" not in registration.json()
    assert client.post("/api/auth/register", json=payload).status_code == 409
    assert client.post("/api/auth/register", json={**payload, "role": "admin"}).status_code == 422
    assert client.post("/api/auth/login", json={**payload, "password": "wrong-password"}).status_code == 401
    for headers in ({}, {"Authorization": "Bearer invalid"}):
        assert client.get("/api/auth/me", headers=headers).status_code == 401
    login = client.post("/api/auth/login", json={"email": payload["email"], "password": payload["password"]})
    assert login.status_code == 200
    identity = client.get("/api/auth/me", headers={"Authorization": f"Bearer {login.json()['access_token']}"})
    assert identity.json() == registration.json()


def test_registration_validation_does_not_echo_password(client):
    password = "shortpw"
    response = client.post("/api/auth/register", json={
        "name": "Asha", "email": "asha@example.com", "password": password,
    })
    assert response.status_code == 422
    assert password not in response.text

