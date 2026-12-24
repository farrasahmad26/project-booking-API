def test_register_success(client):
    response = client.post(
        "/auth/register",
        json={
            "name": "Test User",
            "email": "test@example.com",
            "password": "password123",
        },
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Test User"
    assert response.json()["email"] == "test@example.com"
    assert "password_hash" not in response.json()


def test_register_duplicate_email(client):
    payload = {
        "name": "Test User",
        "email": "test@example.com",
        "password": "password123",
    }

    first_response = client.post("/auth/register", json=payload)
    second_response = client.post("/auth/register", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_register_invalid_email(client):
    response = client.post(
        "/auth/register",
        json={"name": "Test User", "email": "invalid-email", "password": "password123"},
    )

    assert response.status_code == 422


def test_register_missing_password(client):
    response = client.post(
        "/auth/register", json={"name": "Test User", "email": "test@example.com"}
    )

    assert response.status_code == 422


def test_login_success(client):
    client.post(
        "/auth/register",
        json={
            "name": "Login Test",
            "email": "login@example.com",
            "password": "password123",
        },
    )

    response = client.post(
        "/auth/login", json={"email": "login@example.com", "password": "password123"}
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_wrong_password(client):
    client.post(
        "/auth/register",
        json={
            "name": "Login Test",
            "email": "login@example.com",
            "password": "password123",
        },
    )

    response = client.post(
        "/auth/login", json={"email": "login@example.com", "password": "wrongpassword"}
    )

    assert response.status_code == 401


def test_login_unregistered_email(client):
    response = client.post(
        "/auth/login", json={"email": "unknown@example.com", "password": "password123"}
    )

    assert response.status_code == 401
