import math
import os

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .database import get_db, utcnow
from .models import (
    Cycle,
    CycleStatus,
    Machine,
    MachineStatus,
    Reservation,
)
from .schemas import (
    CycleOut,
    CycleStartRequest,
    MachineDetails,
    MachineSummary,
    ReservationCreateRequest,
    ReservationOut,
)

app = FastAPI(title="Laundry Time API", version="1.0.0")
allowed_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type"],
)


def remaining_minutes(cycle: Cycle | None) -> int | None:
    if cycle is None:
        return None
    elapsed = (utcnow() - cycle.start_time).total_seconds() / 60
    return max(0, math.ceil(cycle.duration_minutes - elapsed))


def machine_summary(
    db: Session,
    machine: Machine,
    user_name: str | None = None,
) -> MachineSummary:
    active_cycle = db.scalar(
        select(Cycle)
        .where(Cycle.machine_id == machine.id, Cycle.status == CycleStatus.ACTIVE)
        .order_by(Cycle.start_time.desc(), Cycle.id.desc())
    )
    reservations = db.scalars(
        select(Reservation)
        .where(Reservation.machine_id == machine.id)
        .order_by(Reservation.created_at, Reservation.id)
    ).all()
    reservation_id = None
    queue_position = None
    if user_name:
        for position, reservation in enumerate(reservations, start=1):
            if reservation.user_name == user_name:
                reservation_id = reservation.id
                queue_position = position
                break
    return MachineSummary(
        id=machine.id,
        machine_number=machine.machine_number,
        type=machine.type.value,
        floor_number=machine.floor_number,
        status=machine.status.value,
        remaining_minutes=remaining_minutes(active_cycle),
        queue_count=len(reservations),
        queue_position=queue_position,
        active_cycle_id=active_cycle.id if active_cycle else None,
        active_user_name=active_cycle.user_name if active_cycle else None,
        reservation_id=reservation_id,
    )


def cycle_response(cycle: Cycle) -> CycleOut:
    return CycleOut(
        id=cycle.id,
        machine_id=cycle.machine_id,
        user_name=cycle.user_name,
        start_time=cycle.start_time,
        end_time=cycle.end_time,
        duration_minutes=cycle.duration_minutes,
        status=cycle.status.value,
    )


def reservation_response(reservation: Reservation) -> ReservationOut:
    return ReservationOut(
        id=reservation.id,
        machine_id=reservation.machine_id,
        user_name=reservation.user_name,
        created_at=reservation.created_at,
    )


@app.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(select(1))
    return {"status": "ok"}


@app.get("/api/machines", response_model=list[MachineSummary])
def list_machines(
    user_name: str | None = Query(default=None, min_length=1, max_length=100),
    db: Session = Depends(get_db),
):
    machines = db.scalars(select(Machine).order_by(Machine.id)).all()
    return [machine_summary(db, machine, user_name) for machine in machines]


@app.get("/api/machines/{machine_id}", response_model=MachineDetails)
def get_machine(machine_id: int, db: Session = Depends(get_db)):
    machine = db.get(Machine, machine_id)
    if machine is None:
        raise HTTPException(status_code=404, detail="Machine not found.")

    summary = machine_summary(db, machine)
    cycles = db.scalars(
        select(Cycle)
        .where(Cycle.machine_id == machine.id)
        .order_by(Cycle.start_time.desc(), Cycle.id.desc())
        .limit(50)
    ).all()
    reservations = db.scalars(
        select(Reservation)
        .where(Reservation.machine_id == machine.id)
        .order_by(Reservation.created_at, Reservation.id)
    ).all()
    return MachineDetails(
        **summary.model_dump(),
        cycles=[cycle_response(cycle) for cycle in cycles],
        reservations=[reservation_response(item) for item in reservations],
    )


@app.post("/api/cycles/start", response_model=CycleOut, status_code=201)
def start_cycle(request: CycleStartRequest, db: Session = Depends(get_db)):
    machine = db.scalar(
        select(Machine)
        .where(Machine.machine_number == request.machine_number)
        .with_for_update()
    )
    if machine is None:
        raise HTTPException(status_code=404, detail="Machine not found.")
    if machine.status != MachineStatus.AVAILABLE:
        raise HTTPException(status_code=409, detail="Machine is not available.")

    active_cycle = db.scalar(
        select(Cycle)
        .where(Cycle.machine_id == machine.id, Cycle.status == CycleStatus.ACTIVE)
        .with_for_update()
    )
    if active_cycle is not None:
        raise HTTPException(status_code=409, detail="Machine already has an active cycle.")

    first_reservation = db.scalar(
        select(Reservation)
        .where(Reservation.machine_id == machine.id)
        .order_by(Reservation.created_at, Reservation.id)
        .limit(1)
        .with_for_update()
    )
    if first_reservation and first_reservation.user_name != request.user_name:
        raise HTTPException(
            status_code=409,
            detail="This machine has a queue. The next person in line must start it.",
        )

    duration = request.duration_minutes
    if duration is None:
        duration = 38 if machine.type.value == "Washer" else 45
    cycle = Cycle(
        machine_id=machine.id,
        user_name=request.user_name.strip(),
        start_time=utcnow(),
        duration_minutes=duration,
        status=CycleStatus.ACTIVE,
    )
    machine.status = MachineStatus.IN_USE
    db.add(cycle)
    if first_reservation:
        db.delete(first_reservation)
    db.commit()
    db.refresh(cycle)
    return cycle_response(cycle)


@app.put("/api/cycles/complete/{cycle_id}", response_model=CycleOut)
def complete_cycle(cycle_id: int, db: Session = Depends(get_db)):
    cycle = db.get(Cycle, cycle_id)
    if cycle is None:
        raise HTTPException(status_code=404, detail="Cycle not found.")

    machine = db.scalar(
        select(Machine).where(Machine.id == cycle.machine_id).with_for_update()
    )
    if machine is None:
        raise HTTPException(status_code=404, detail="Machine not found.")
    cycle = db.scalar(
        select(Cycle).where(Cycle.id == cycle_id).with_for_update()
    )
    if cycle is None:
        raise HTTPException(status_code=404, detail="Cycle not found.")
    if cycle.status != CycleStatus.ACTIVE:
        raise HTTPException(status_code=409, detail="Cycle is already completed.")

    cycle.status = CycleStatus.COMPLETED
    cycle.end_time = utcnow()
    machine.status = MachineStatus.AVAILABLE
    db.commit()
    db.refresh(cycle)
    return cycle_response(cycle)


@app.post("/api/reservations", response_model=ReservationOut, status_code=201)
def create_reservation(
    request: ReservationCreateRequest,
    db: Session = Depends(get_db),
):
    machine = db.scalar(
        select(Machine)
        .where(Machine.machine_number == request.machine_number)
        .with_for_update()
    )
    if machine is None:
        raise HTTPException(status_code=404, detail="Machine not found.")
    if machine.status != MachineStatus.IN_USE:
        raise HTTPException(
            status_code=409,
            detail="Reservations are only available for machines currently in use.",
        )

    reservation = Reservation(
        machine_id=machine.id,
        user_name=request.user_name.strip(),
    )
    db.add(reservation)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="You are already in this machine's queue.",
        ) from error
    db.refresh(reservation)
    return reservation_response(reservation)


@app.delete("/api/reservations/{reservation_id}", status_code=204)
def delete_reservation(
    reservation_id: int,
    user_name: str = Query(min_length=1, max_length=100),
    db: Session = Depends(get_db),
):
    existing = db.scalar(
        select(Reservation)
        .where(
            Reservation.id == reservation_id,
            Reservation.user_name == user_name,
        )
    )
    if existing is None:
        raise HTTPException(status_code=404, detail="Reservation not found.")
    db.scalar(
        select(Machine)
        .where(Machine.id == existing.machine_id)
        .with_for_update()
    )
    reservation = db.scalar(
        select(Reservation)
        .where(
            Reservation.id == reservation_id,
            Reservation.user_name == user_name,
        )
        .with_for_update()
    )
    if reservation is None:
        raise HTTPException(status_code=404, detail="Reservation not found.")
    db.delete(reservation)
    db.commit()
