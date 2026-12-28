from decimal import Decimal

from app.models.booking import Booking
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


def get_second_user_token(client):
    client.post(
        "/auth/register",
        json={
            "name": "Second User",
            "email": "user2@example.com",
            "password": "password123",
        },
    )

    response = client.post(
        "/auth/login", json={"email": "user2@example.com", "password": "password123"}
    )

    return response.json()["access_token"]


def create_venue(client, admin_token):
    response = client.post(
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

    return response.json()["id"]


def create_schedule(client, admin_token, venue_id):
    response = client.post(
        "/schedules/",
        json={
            "venue_id": venue_id,
            "start_time": "2027-01-10T09:00:00",
            "end_time": "2027-01-10T11:00:00",
            "is_available": True,
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    return response.json()["id"]


def test_user_create_booking(client, db_session):
    admin_token = get_admin_token(client, db_session)

    venue_id = create_venue(client, admin_token)

    schedule_id = create_schedule(client, admin_token, venue_id)

    user_token = get_user_token(client)

    response = client.post(
        "/bookings/",
        json={"schedule_id": schedule_id},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert response.status_code == 201
    assert response.json()["schedule_id"] == schedule_id
    assert response.json()["status"] == "confirmed"
    assert response.json()["total_price"] == "300000.00"


def test_user_cannot_book_same_schedule_twice(client, db_session):
    admin_token = get_admin_token(client, db_session)

    venue_id = create_venue(client, admin_token)

    schedule_id = create_schedule(client, admin_token, venue_id)

    user_token = get_user_token(client)

    headers_user = {"Authorization": f"Bearer {user_token}"}

    first_response = client.post(
        "/bookings/", json={"schedule_id": schedule_id}, headers=headers_user
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/bookings", json={"schedule_id": schedule_id}, headers=headers_user
    )

    assert second_response.status_code == 409


def test_another_user_cannot_book_unavailable_schedule(client, db_session):
    admin_token = get_admin_token(client, db_session)

    venue_id = create_venue(client, admin_token)
    schedule_id = create_schedule(client, admin_token, venue_id)

    user_token = get_user_token(client)

    first_response = client.post(
        "/bookings",
        json={"schedule_id": schedule_id},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert first_response.status_code == 201

    second_user_token = get_second_user_token(client)

    second_response = client.post(
        "/bookings",
        json={"schedule_id": schedule_id},
        headers={"Authorization": f"Bearer {second_user_token}"},
    )

    assert second_response.status_code == 409


def test_user_cannot_book_past_schedule(client, db_session):
    admin_token = get_admin_token(client, db_session)

    venue_id = create_venue(client, admin_token)

    schedule_response = client.post(
        "/schedules/",
        json={
            "venue_id": venue_id,
            "start_time": "2025-01-10T09:00:00",
            "end_time": "2025-01-10T11:00:00",
            "is_available": True,
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    schedule_id = schedule_response.json()["id"]

    user_token = get_user_token(client)

    response = client.post(
        "/bookings/",
        json={"schedule_id": schedule_id},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert response.status_code == 409


def test_booking_total_price_calculation(client, db_session):
    admin_token = get_admin_token(client, db_session)

    venue_id = create_venue(client, admin_token)

    schedule_response = client.post(
        "/schedules/",
        json={
            "venue_id": venue_id,
            "start_time": "2027-01-10T09:00:00",
            "end_time": "2027-01-10T12:00:00",
            "is_available": True,
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    schedule_id = schedule_response.json()["id"]

    user_token = get_user_token(client)

    response = client.post(
        "/bookings/",
        json={"schedule_id": schedule_id},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert response.status_code == 201
    assert response.json()["total_price"] == "450000.00"


def test_user_get_own_bookings(client, db_session):
    admin_token = get_admin_token(client, db_session)

    venue_id = create_venue(client, admin_token)
    schedule_id = create_schedule(client, admin_token, venue_id)

    user_token = get_user_token(client)

    booking_response = client.post(
        "/bookings",
        json={"schedule_id": schedule_id},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert booking_response.status_code == 201

    response = client.get(
        "/bookings/me", headers={"Authorization": f"Bearer {user_token}"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["schedule_id"] == schedule_id
    assert response.json()[0]["status"] == "confirmed"


def test_admin_get_all_bookings(client, db_session):
    admin_token = get_admin_token(client, db_session)

    venue_id_1 = create_venue(client, admin_token)
    schedule_id_1 = create_schedule(client, admin_token, venue_id_1)

    venue_id_2 = create_venue(client, admin_token)
    schedule_id_2 = create_schedule(client, admin_token, venue_id_2)

    user_token_1 = get_user_token(client)

    response_1 = client.post(
        "/bookings/",
        json={"schedule_id": schedule_id_1},
        headers={"Authorization": f"Bearer {user_token_1}"},
    )

    assert response_1.status_code == 201

    user_token_2 = get_second_user_token(client)

    response_2 = client.post(
        "/bookings/",
        json={"schedule_id": schedule_id_2},
        headers={"Authorization": f"Bearer {user_token_2}"},
    )

    assert response_2.status_code == 201

    response = client.get(
        "/bookings/", headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_user_cannot_get_all_bookings(client):
    user_token = get_user_token(client)

    response = client.get(
        "/bookings/", headers={"Authorization": f"Bearer {user_token}"}
    )

    assert response.status_code == 403


def test_user_can_cancel_own_booking(client, db_session):
    admin_token = get_admin_token(client, db_session)
    user_token = get_user_token(client)

    venue_id = create_venue(client, admin_token)
    schedule_id = create_schedule(client, admin_token, venue_id)

    booking_response = client.post(
        "/bookings/",
        json={"schedule_id": schedule_id},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    booking_id = booking_response.json()["id"]

    response = client.delete(
        f"/bookings/{booking_id}", headers={"Authorization": f"Bearer {user_token}"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"


def test_user_cannot_cancel_another_users_booking(client, db_session):
    admin_token = get_admin_token(client, db_session)
    user_token = get_user_token(client)
    second_user_token = get_second_user_token(client)

    venue_id = create_venue(client, admin_token)
    schedule_id = create_schedule(client, admin_token, venue_id)

    booking_response = client.post(
        "/bookings/",
        json={"schedule_id": schedule_id},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    booking_id = booking_response.json()["id"]

    response = client.delete(
        f"/bookings/{booking_id}",
        headers={"Authorization": f"Bearer {second_user_token}"},
    )

    assert response.status_code == 403


def test_admin_can_cancel_another_users_booking(client, db_session):
    admin_token = get_admin_token(client, db_session)
    user_token = get_user_token(client)

    venue_id = create_venue(client, admin_token)
    schedule_id = create_schedule(client, admin_token, venue_id)

    booking_response = client.post(
        "/bookings/",
        json={"schedule_id": schedule_id},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    booking_id = booking_response.json()["id"]

    response = client.delete(
        f"/bookings/{booking_id}", headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"


def test_user_cannot_cancel_already_cancelled_booking(client, db_session):
    admin_token = get_admin_token(client, db_session)
    user_token = get_user_token(client)

    venue_id = create_venue(client, admin_token)
    schedule_id = create_schedule(client, admin_token, venue_id)

    booking_response = client.post(
        "/bookings/",
        json={"schedule_id": schedule_id},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    booking_id = booking_response.json()["id"]

    first_response = client.delete(
        f"/bookings/{booking_id}", headers={"Authorization": f"Bearer {user_token}"}
    )

    assert first_response.status_code == 200

    second_response = client.delete(
        f"/bookings/{booking_id}", headers={"Authorization": f"Bearer {user_token}"}
    )

    assert second_response.status_code == 409


def test_user_cannot_cancel_past_booking(client, db_session):
    admin_token = get_admin_token(client, db_session)
    user_token = get_user_token(client)

    venue_id = create_venue(client, admin_token)

    schedule_response = client.post(
        "/schedules/",
        json={
            "venue_id": venue_id,
            "start_time": "2025-01-10T09:00:00",
            "end_time": "2025-01-10T11:00:00",
            "is_available": True,
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    schedule_id = schedule_response.json()["id"]

    user = db_session.query(User).filter(User.email == "user@example.com").first()

    booking = Booking(
        user_id=user.id,
        schedule_id=schedule_id,
        total_price=Decimal("300000.00"),
        status="confirmed",
    )

    db_session.add(booking)
    db_session.commit()
    db_session.refresh(booking)

    response = client.delete(
        f"/bookings/{booking.id}", headers={"Authorization": f"Bearer {user_token}"}
    )

    assert response.status_code == 409


def test_cancel_nonexistent_booking(client):
    user_token = get_user_token(client)

    response = client.delete(
        "/bookings/99999", headers={"Authorization": f"Bearer {user_token}"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Booking not found"


def test_user_cannot_book_nonexistent_schedule(client):
    user_token = get_user_token(client)

    response = client.post(
        "/bookings/",
        json={"schedule_id": 99999},
        headers={"Authorization": f"Bearer {user_token}"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Schedule not found"
