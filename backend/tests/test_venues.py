from app.models.user import User


def get_admin_token(client, db_session):
    client.post(
        "/auth/register",
        json={
            "name": "Admin Test",
            "email": "admin@example.com",
            "password": "password123",
        },
    )

    user = db_session.query(User).filter(User.email == "admin@example.com").first()

    user.role = "admin"
    db_session.commit()

    response = client.post(
        "/auth/login", json={"email": "admin@example.com", "password": "password123"}
    )

    token = response.json()["access_token"]
    return token


def get_user_token(client):
    client.post(
        "/auth/register",
        json={
            "name": "Regular User",
            "email": "user@example.com",
            "password": "password123",
        },
    )

    response = client.post(
        "/auth/login", json={"email": "user@example.com", "password": "password123"}
    )

    return response.json()["access_token"]


def test_admin_create_venue(client, db_session):
    token = get_admin_token(client, db_session)

    response = client.post(
        "/venues/",
        json={
            "name": "Garuda Futsal Arena",
            "description": "Indoor futsal court",
            "location": "Jakarta Selatan",
            "capacity": 20,
            "price_per_hour": 150000,
        },
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Garuda Futsal Arena"
    assert response.json()["capacity"] == 20
    assert "id" in response.json()


def test_user_cannot_create_venue(client):
    token = get_user_token(client)

    response = client.post(
        "/venues/",
        json={
            "name": "User Venue",
            "description": "Test venue",
            "location": "Jakarta",
            "capacity": 20,
            "price_per_hour": 100000,
        },
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 403


def test_get_venues(client, db_session):
    token = get_admin_token(client, db_session)

    create_response = client.post(
        "/venues/",
        json={
            "name": "Garuda Futsal Arena",
            "description": "Indoor futsal court",
            "location": "Jakarta Selatan",
            "capacity": 20,
            "price_per_hour": 150000,
        },
        headers={"Authorization": f"Bearer {token}"},
    )

    assert create_response.status_code == 201

    venue_id = create_response.json()["id"]

    response = client.get("/venues/", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    assert len(response.json()) == 1

    detail_response = client.get(
        f"/venues/{venue_id}", headers={"Authorization": f"Bearer {token}"}
    )

    assert detail_response.status_code == 200
    assert detail_response.json()["id"] == venue_id


def test_admin_update_venue(client, db_session):
    token = get_admin_token(client, db_session)

    create_response = client.post(
        "/venues/",
        json={
            "name": "Garuda Futsal Arena",
            "description": "Indoor futsal court",
            "location": "Jakarta Selatan",
            "capacity": 20,
            "price_per_hour": 150000,
        },
        headers={"Authorization": f"Bearer {token}"},
    )

    venue_id = create_response.json()["id"]

    response = client.put(
        f"/venues/{venue_id}",
        json={"name": "Garuda Futsal Premium", "capacity": 30},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Garuda Futsal Premium"
    assert response.json()["capacity"] == 30


def test_user_cannot_update_venue(client, db_session):
    admin_token = get_admin_token(client, db_session)

    create_response = client.post(
        "/venues/",
        json={
            "name": "Garuda Futsal Arena",
            "description": "Indoor futsal court",
            "location": "Jakarta Selatan",
            "capacity": 20,
            "price_per_hour": 150000,
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    venue_id = create_response.json()["id"]

    user_token = get_user_token(client)

    response = client.put(
        f"/venues/{venue_id}",
        json={"name": "Hacked Venue"},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert response.status_code == 403


def test_admin_delete_venue(client, db_session):
    token = get_admin_token(client, db_session)

    create_response = client.post(
        "/venues/",
        json={
            "name": "Garuda Futsal Arena",
            "description": "Indoor futsal court",
            "location": "Jakarta Selatan",
            "capacity": 20,
            "price_per_hour": 150000,
        },
        headers={"Authorization": f"Bearer {token}"},
    )

    venue_id = create_response.json()["id"]

    response = client.delete(
        f"/venues/{venue_id}", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200

    detail_response = client.get(
        f"/venues/{venue_id}", headers={"Authorization": f"Bearer {token}"}
    )

    assert detail_response.status_code == 404


def test_venue_not_found(client):
    token = get_user_token(client)

    response = client.get(
        "/venues/999999", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 404
