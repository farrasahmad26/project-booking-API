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


def test_admin_create_schedule(client, db_session):
    admin_token = get_admin_token(client, db_session)

    venue_response = client.post(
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

    venue_id = venue_response.json()["id"]

    response = client.post(
        "/schedules/",
        json={
            "venue_id": venue_id,
            "start_time": "2027-01-10T09:00:00",
            "end_time": "2027-01-10T10:00:00",
            "is_available": True,
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 201
    assert response.json()["venue_id"] == venue_id
    assert response.json()["is_available"] is True


def test_user_cannot_create_schedule(client, db_session):
    admin_token = get_admin_token(client, db_session)

    venue_response = client.post(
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

    venue_id = venue_response.json()["id"]

    user_token = get_user_token(client)

    response = client.post(
        "/schedules/",
        json={
            "venue_id": venue_id,
            "start_time": "2027-01-10T09:00:00",
            "end_time": "2027-01-10T10:00:00",
            "is_available": True,
        },
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert response.status_code == 403


def test_get_schedules(client, db_session):
    admin_token = get_admin_token(client, db_session)

    venue_response = client.post(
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

    venue_id = venue_response.json()["id"]

    client.post(
        "/schedules/",
        json={
            "venue_id": venue_id,
            "start_time": "2027-01-10T09:00:00",
            "end_time": "2027-01-10T10:00:00",
            "is_available": True,
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    response = client.get(
        "/schedules/", headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["venue_id"] == venue_id


def test_create_schedule_invalid_time_range(client, db_session):
    admin_token = get_admin_token(client, db_session)

    venue_response = client.post(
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

    venue_id = venue_response.json()["id"]

    response = client.post(
        "/schedules/",
        json={
            "venue_id": venue_id,
            "start_time": "2027-01-10T10:00:00",
            "end_time": "2027-01-10T09:00:00",
            "is_available": True,
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 422


def test_create_schedule_overlap(client, db_session):
    admin_token = get_admin_token(client, db_session)

    venue_response = client.post(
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

    venue_id = venue_response.json()["id"]

    headers = {"Authorization": f"Bearer {admin_token}"}

    first_response = client.post(
        "/schedules/",
        json={
            "venue_id": venue_id,
            "start_time": "2027-01-10T09:00:00",
            "end_time": "2027-01-10T11:00:00",
            "is_available": True,
        },
        headers=headers,
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/schedules/",
        json={
            "venue_id": venue_id,
            "start_time": "2027-01-10T10:00:00",
            "end_time": "2027-01-10T12:00:00",
            "is_available": True,
        },
        headers=headers,
    )

    assert second_response.status_code == 409


def test_admin_update_schedule(client, db_session):
    admin_token = get_admin_token(client, db_session)

    venue_response = client.post(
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

    venue_id = venue_response.json()["id"]

    headers = {"Authorization": f"Bearer {admin_token}"}

    schedule_response = client.post(
        "/schedules/",
        json={
            "venue_id": venue_id,
            "start_time": "2027-01-10T09:00:00",
            "end_time": "2027-01-10T11:00:00",
            "is_available": True,
        },
        headers=headers,
    )

    schedule_id = schedule_response.json()["id"]

    response = client.put(
        f"/schedules/{schedule_id}",
        json={"start_time": "2027-01-10T10:00:00", "end_time": "2027-01-10T12:00:00"},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["start_time"] == "2027-01-10T10:00:00"
    assert response.json()["end_time"] == "2027-01-10T12:00:00"


def test_user_cannot_update_schedule(client, db_session):
    admin_token = get_admin_token(client, db_session)

    venue_response = client.post(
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

    venue_id = venue_response.json()["id"]

    schedule_response = client.post(
        "/schedules/",
        json={
            "venue_id": venue_id,
            "start_time": "2027-01-10T09:00:00",
            "end_time": "2027-01-10T11:00:00",
            "is_available": True,
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    schedule_id = schedule_response.json()["id"]

    user_token = get_user_token(client)

    response = client.put(
        f"/schedules/{schedule_id}",
        json={"is_available": False},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert response.status_code == 403


def test_admin_delete_schedule(client, db_session):
    admin_token = get_admin_token(client, db_session)

    venue_response = client.post(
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

    venue_id = venue_response.json()["id"]
    headers = {"Authorization": f"Bearer {admin_token}"}

    schedule_response = client.post(
        "/schedules/",
        json={
            "venue_id": venue_id,
            "start_time": "2027-01-10T09:00:00",
            "end_time": "2027-01-10T11:00:00",
            "is_available": True,
        },
        headers=headers,
    )

    schedule_id = schedule_response.json()["id"]

    response = client.delete(f"/schedules/{schedule_id}", headers=headers)

    assert response.status_code == 200

    get_response = client.get(f"/schedules/{schedule_id}", headers=headers)

    assert get_response.status_code == 404


def test_user_cannot_delete_schedule(client, db_session):
    admin_token = get_admin_token(client, db_session)

    venue_response = client.post(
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

    venue_id = venue_response.json()["id"]
    headers = {"Authorization": f"Bearer {admin_token}"}

    schedule_response = client.post(
        "/schedules/",
        json={
            "venue_id": venue_id,
            "start_time": "2027-01-10T09:00:00",
            "end_time": "2027-01-10T11:00:00",
            "is_available": True,
        },
        headers=headers,
    )

    schedule_id = schedule_response.json()["id"]

    user_token = get_user_token(client)

    response = client.delete(
        f"/schedules/{schedule_id}", headers={"Authorization": f"Bearer {user_token}"}
    )

    assert response.status_code == 403


def test_admin_cannot_delete_schedule_with_booking(client, db_session):
    admin_token = get_admin_token(client, db_session)

    headers_admin = {"Authorization": f"Bearer {admin_token}"}

    venue_response = client.post(
        "/venues/",
        json={
            "name": "Garuda Futsal Arena",
            "description": "Indoor futsal court",
            "location": "Jakarta Selatan",
            "capacity": 20,
            "price_per_hour": 150000,
        },
        headers=headers_admin,
    )

    venue_id = venue_response.json()["id"]

    schedule_response = client.post(
        "/schedules/",
        json={
            "venue_id": venue_id,
            "start_time": "2027-01-10T09:00:00",
            "end_time": "2027-01-10T11:00:00",
            "is_available": True,
        },
        headers=headers_admin,
    )

    schedule_id = schedule_response.json()["id"]

    user_token = get_user_token(client)

    booking_response = client.post(
        "/bookings/",
        json={"schedule_id": schedule_id},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert booking_response.status_code == 201

    delete_response = client.delete(f"/schedules/{schedule_id}", headers=headers_admin)

    assert delete_response.status_code == 409
