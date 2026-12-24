from app.core.auth import get_current_user
from app.core.authorization import require_role
from app.db.dependencies import get_db
from app.models.booking import Booking
from app.models.schedule import Schedule
from app.models.user import User
from app.models.venue import Venue
from app.schemas.schedule import ScheduleCreate, ScheduleResponse, ScheduleUpdate
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

router = APIRouter(prefix="/schedules", tags=["Schedules"])


@router.post("/", response_model=ScheduleResponse, status_code=status.HTTP_201_CREATED)
def create_schedule(
    schedule_data: ScheduleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    venue = db.query(Venue).filter(Venue.id == schedule_data.venue_id).first()

    if venue is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Venue not found"
        )

    overlapping_schedule = (
        db.query(Schedule)
        .filter(
            Schedule.venue_id == schedule_data.venue_id,
            Schedule.start_time < schedule_data.end_time,
            Schedule.end_time > schedule_data.start_time,
        )
        .first()
    )

    if overlapping_schedule:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Schedule overlaps with an existing schedule",
        )

    new_schedule = Schedule(
        venue_id=schedule_data.venue_id,
        start_time=schedule_data.start_time,
        end_time=schedule_data.end_time,
        is_available=schedule_data.is_available,
    )

    db.add(new_schedule)
    db.commit()
    db.refresh(new_schedule)

    return new_schedule


@router.get("/", response_model=list[ScheduleResponse])
def get_all_schedules(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    schedules = db.query(Schedule).all()

    return schedules


@router.get("/{schedule_id}", response_model=ScheduleResponse)
def get_schedule_by_id(
    schedule_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()

    if schedule is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Schedule not found"
        )

    return schedule


@router.put("/{schedule_id}", response_model=ScheduleResponse)
def update_schedule(
    schedule_id: int,
    schedule_data: ScheduleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()

    if schedule is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Schedule not found"
        )

    active_booking = (
        db.query(Booking)
        .filter(Booking.schedule_id == schedule.id, Booking.status == "confirmed")
        .first()
    )

    if active_booking:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot update a schedule with an active booking",
        )

    update_data = schedule_data.model_dump(exclude_unset=True)

    new_start_time = update_data.get("start_time", schedule.start_time)
    new_end_time = update_data.get("end_time", schedule.end_time)

    overlapping_schedule = (
        db.query(Schedule)
        .filter(
            Schedule.venue_id == schedule.venue_id,
            Schedule.id != schedule.id,
            Schedule.start_time < new_end_time,
            Schedule.end_time > new_start_time,
        )
        .first()
    )

    if overlapping_schedule:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Schedule overlaps with an existing schedule",
        )

    if new_end_time <= new_start_time:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="End time must be after start time",
        )

    for key, value in update_data.items():
        setattr(schedule, key, value)

    db.commit()
    db.refresh(schedule)

    return schedule


@router.delete("/{schedule_id}")
def delete_schedule(
    schedule_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()

    if schedule is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Schedule not found"
        )

    booking_history = (
        db.query(Booking).filter(Booking.schedule_id == schedule.id).first()
    )

    if booking_history:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete a schedule with booking history",
        )

    db.delete(schedule)
    db.commit()

    return {"message": "Schedule deleted successfully"}
