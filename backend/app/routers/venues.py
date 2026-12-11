from email.policy import HTTP

from app.core.auth import get_current_user
from app.core.authorization import require_role
from app.db.dependencies import get_db
from app.models.user import User
from app.models.venue import Venue
from app.schemas.venue import VenueCreate, VenueResponse, VenueUpdate
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

router = APIRouter(prefix="/venues", tags=["Venues"])


@router.post(
    "/",
    response_model=VenueResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role("admin"))],
)
def create_venue(venue_data: VenueCreate, db: Session = Depends(get_db)):
    new_venue = Venue(
        name=venue_data.name,
        description=venue_data.description,
        location=venue_data.location,
        capacity=venue_data.capacity,
        price_per_hour=venue_data.price_per_hour,
    )

    db.add(new_venue)
    db.commit()
    db.refresh(new_venue)

    return new_venue


@router.get("/", response_model=list[VenueResponse])
def get_all_venues(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    venues = db.query(Venue).all()

    return venues


@router.get("/{venue_id}", response_model=VenueResponse)
def get_venue(
    venue_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    venue = db.query(Venue).filter(Venue.id == venue_id).first()

    if venue is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Venue not found"
        )

    return venue


@router.put("/{venue_id}", response_model=VenueResponse)
def update_venue(
    venue_id: int,
    venue_data: VenueUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    venue = db.query(Venue).filter(Venue.id == venue_id).first()

    if venue is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Venue not found"
        )

    update_data = venue_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(venue, key, value)

    db.commit()
    db.refresh(venue)

    return venue


@router.delete(
    "/{venue_id}",
)
def delete_venue(
    venue_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    venue = db.query(Venue).filter(Venue.id == venue_id).first()

    if venue is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Venue not found"
        )

    db.delete(venue)
    db.commit()

    return {"message": "Venue deleted successfully"}
