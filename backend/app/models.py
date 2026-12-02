from datetime import datetime
from enum import Enum as PythonEnum

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum as SqlEnum,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class MachineType(str, PythonEnum):
    WASHER = "Washer"
    DRYER = "Dryer"


class MachineStatus(str, PythonEnum):
    AVAILABLE = "Available"
    IN_USE = "In Use"
    MAINTENANCE = "Maintenance"


class CycleStatus(str, PythonEnum):
    ACTIVE = "Active"
    COMPLETED = "Completed"


def enum_values(enum_class):
    return [member.value for member in enum_class]


class Machine(Base):
    __tablename__ = "machines"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    machine_number: Mapped[str] = mapped_column(String(10), unique=True, nullable=False)
    type: Mapped[MachineType] = mapped_column(
        SqlEnum(MachineType, values_callable=enum_values, name="machine_type"),
        nullable=False,
    )
    floor_number: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[MachineStatus] = mapped_column(
        SqlEnum(MachineStatus, values_callable=enum_values, name="machine_status"),
        nullable=False,
        default=MachineStatus.AVAILABLE,
    )


class Cycle(Base):
    __tablename__ = "cycles"
    __table_args__ = (
        CheckConstraint(
            "duration_minutes BETWEEN 1 AND 240",
            name="cycles_duration_range",
        ),
        Index("idx_cycles_machine_status_start", "machine_id", "status", "start_time"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    machine_id: Mapped[int] = mapped_column(
        ForeignKey("machines.id", ondelete="CASCADE"), nullable=False
    )
    user_name: Mapped[str] = mapped_column(String(100), nullable=False)
    start_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[CycleStatus] = mapped_column(
        SqlEnum(CycleStatus, values_callable=enum_values, name="cycle_status"),
        nullable=False,
        default=CycleStatus.ACTIVE,
    )


class Reservation(Base):
    __tablename__ = "reservations"
    __table_args__ = (
        UniqueConstraint(
            "machine_id", "user_name", name="uq_reservations_machine_user"
        ),
        Index("idx_reservations_machine_queue", "machine_id", "created_at", "id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    machine_id: Mapped[int] = mapped_column(
        ForeignKey("machines.id", ondelete="CASCADE"), nullable=False
    )
    user_name: Mapped[str] = mapped_column(String(100), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
