from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class BookingCreate(BaseModel):
    schedule_id: int


class BookingResponse(BaseModel):
    id: int
    user_id: int
    schedule_id: int
    total_price: Decimal
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}
