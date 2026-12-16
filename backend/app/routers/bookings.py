from datetime import datetime
from decimal import Decimal

from app.core.auth import get_current_user
from app.core.authorization import require_role
from app.db.dependencies import get_db
from app.models.booking import Booking
from app.models.schedule import Schedule
from app.models.user import User
from app.schemas.booking import BookingCreate, BookingResponse
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

router = APIRouter(prefix="/bookings", tags=["Bookings"])


@router.post("/", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
def create_booking(
    booking_data: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    schedule = (
        db.query(Schedule)
        .filter(Schedule.id == booking_data.schedule_id)
        .with_for_update()
        .first()
    )

    if schedule is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Schedule not found"
        )

    if schedule.start_time <= datetime.now():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot book a schedule in the past",
        )

    if not schedule.is_available:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Schedule is already booked"
        )

    venue = schedule.venue

    duration_seconds = (schedule.end_time - schedule.start_time).total_seconds()

    duration_hours = Decimal(str(duration_seconds)) / Decimal("3600")

    total_price = venue.price_per_hour * duration_hours

    new_booking = Booking(
        user_id=current_user.id,
        schedule_id=schedule.id,
        total_price=total_price,
        status="confirmed",
    )

    schedule.is_available = False

    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)

    return new_booking


@router.get("/me", response_model=list[BookingResponse])
def get_my_bookings(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    bookings = db.query(Booking).filter(Booking.user_id == current_user.id).all()

    return bookings


@router.get("/", response_model=list[BookingResponse])
def get_all_bookings(
    db: Session = Depends(get_db), current_user: User = Depends(require_role("admin"))
):
    bookings = db.query(Booking).all()

    return bookings


@router.delete("/{booking_id}", response_model=BookingResponse)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking = (
        db.query(Booking).filter(Booking.id == booking_id).with_for_update().first()
    )

    if booking is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found"
        )

    if booking.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to cancel this booking",
        )

    if booking.status == "cancelled":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Booking has already been cancelled",
        )

    schedule = (
        db.query(Schedule)
        .filter(Schedule.id == booking.schedule_id)
        .with_for_update()
        .first()
    )

    if schedule is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Schedule not found"
        )

    if schedule.start_time <= datetime.now():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot cancel a booking after the schedule has started",
        )

    booking.status = "cancelled"
    schedule.is_available = True

    db.commit()
    db.refresh(booking)

    return booking
