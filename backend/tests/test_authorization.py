from app.models.user import User


def test_user_cannot_access_admin_endpoint(client):
    client.post(
        "/auth/register",
        json={
            "name": "Regular User",
            "email": "user@example.com",
            "password": "password123",
        },
    )

    login_response = client.post(
        "/auth/login", json={"email": "user@example.com", "password": "password123"}
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/users/admin-only", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403


def test_admin_can_access_admin_endpoint(client, db_session):
    client.post(
        "/auth/register",
        json={
            "name": "Admin User",
            "email": "admin@example.com",
            "password": "password123",
        },
    )

    user = db_session.query(User).filter(User.email == "admin@example.com").first()

    user.role = "admin"
    db_session.commit()

    login_response = client.post(
        "/auth/login", json={"email": "admin@example.com", "password": "password123"}
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/users/admin-only", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200


def test_user_can_access_normal_endpoint(client):
    client.post(
        "/auth/register",
        json={
            "name": "Regular User",
            "email": "user2@example.com",
            "password": "password123",
        },
    )

    login_response = client.post(
        "/auth/login", json={"email": "user2@example.com", "password": "password123"}
    )

    token = login_response.json()["access_token"]

    response = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
