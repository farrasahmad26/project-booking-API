from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class VenueCreate(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    description: str | None = None
    location: str = Field(min_length=3, max_length=255)
    capacity: int = Field(gt=0)
    price_per_hour: Decimal = Field(gt=0)


class VenueUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=3, max_length=100)
    description: str | None = None
    location: str | None = Field(default=None, min_length=3, max_length=255)
    capacity: int | None = Field(default=None, gt=0)
    price_per_hour: Decimal | None = Field(default=None, gt=0)


class VenueResponse(BaseModel):
    id: int
    name: str
    description: str | None
    location: str
    capacity: int
    price_per_hour: Decimal
    created_at: datetime

    model_config = {"from_attributes": True}
