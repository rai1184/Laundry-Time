from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class MachineSummary(BaseModel):
    id: int
    machine_number: str
    type: str
    floor_number: int
    status: str
    remaining_minutes: int | None
    queue_count: int
    queue_position: int | None
    active_cycle_id: int | None
    active_user_name: str | None
    reservation_id: int | None


class CycleOut(BaseModel):
    id: int
    machine_id: int
    user_name: str
    start_time: datetime
    end_time: datetime | None
    duration_minutes: int
    status: str


class ReservationOut(BaseModel):
    id: int
    machine_id: int
    user_name: str
    created_at: datetime


class MachineDetails(MachineSummary):
    cycles: list[CycleOut]
    reservations: list[ReservationOut]


class CycleStartRequest(BaseModel):
    machine_number: str = Field(min_length=1, max_length=10)
    user_name: str = Field(min_length=1, max_length=100)
    duration_minutes: int | None = Field(default=None, ge=1, le=240)

    @field_validator("machine_number", "user_name")
    @classmethod
    def strip_nonblank_values(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This value cannot be blank.")
        return value


class ReservationCreateRequest(BaseModel):
    machine_number: str = Field(min_length=1, max_length=10)
    user_name: str = Field(min_length=1, max_length=100)

    @field_validator("machine_number", "user_name")
    @classmethod
    def strip_nonblank_values(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This value cannot be blank.")
        return value
