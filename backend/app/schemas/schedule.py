from datetime import datetime

from pydantic import BaseModel, model_validator


class ScheduleCreate(BaseModel):
    venue_id: int
    start_time: datetime
    end_time: datetime
    is_available: bool = True

    @model_validator(mode="after")
    def validate_time_range(self):
        if self.end_time <= self.start_time:
            raise ValueError("End time must be after start time")

        return self


class ScheduleUpdate(BaseModel):
    start_time: datetime | None = None
    end_time: datetime | None = None
    is_available: bool | None = None

    @model_validator(mode="after")
    def validate_time_range(self):
        if self.start_time is not None and self.end_time is not None:
            if self.end_time <= self.start_time:
                raise ValueError("End time must be after start time")

        return self


class ScheduleResponse(BaseModel):
    id: int
    venue_id: int
    start_time: datetime
    end_time: datetime
    is_available: bool
    created_at: datetime

    model_config = {"from_attributes": True}
