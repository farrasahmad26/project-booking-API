def test_openapi_schema(client):
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert "/users/me" in response.json()["paths"]


def test_get_me_success(client):
    client.post(
        "/auth/register",
        json={
            "name": "Test User",
            "email": "me@example.com",
            "password": "password123",
        },
    )

    login_response = client.post(
        "/auth/login", json={"email": "me@example.com", "password": "password123"}
    )

    token = login_response.json()["access_token"]

    response = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    assert response.json()["email"] == "me@example.com"
    assert response.json()["name"] == "Test User"


def test_get_me_without_token(client):
    response = client.get("/users/me")

    assert response.status_code == 401


def test_get_me_invalid_token(client):
    response = client.get("users/me", headers={"Authorization": "Bearer invalid-token"})

    assert response.status_code == 401
