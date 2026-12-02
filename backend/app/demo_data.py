from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker

from .database import Base, utcnow
from .models import (
    Cycle,
    CycleStatus,
    Machine,
    MachineStatus,
    MachineType,
    Reservation,
)


def initialize_demo_database(engine: Engine) -> None:
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(bind=engine, expire_on_commit=False)

    with session_factory() as db:
        existing_machine = db.scalar(select(Machine.id).limit(1))
        if existing_machine is not None:
            return

        machines = [
            Machine(
                machine_number="W-101",
                type=MachineType.WASHER,
                floor_number=1,
                status=MachineStatus.AVAILABLE,
            ),
            Machine(
                machine_number="W-102",
                type=MachineType.WASHER,
                floor_number=1,
                status=MachineStatus.IN_USE,
            ),
            Machine(
                machine_number="W-103",
                type=MachineType.WASHER,
                floor_number=1,
                status=MachineStatus.AVAILABLE,
            ),
            Machine(
                machine_number="W-104",
                type=MachineType.WASHER,
                floor_number=1,
                status=MachineStatus.MAINTENANCE,
            ),
            Machine(
                machine_number="D-101",
                type=MachineType.DRYER,
                floor_number=1,
                status=MachineStatus.AVAILABLE,
            ),
            Machine(
                machine_number="D-102",
                type=MachineType.DRYER,
                floor_number=1,
                status=MachineStatus.IN_USE,
            ),
            Machine(
                machine_number="D-103",
                type=MachineType.DRYER,
                floor_number=1,
                status=MachineStatus.AVAILABLE,
            ),
            Machine(
                machine_number="D-104",
                type=MachineType.DRYER,
                floor_number=1,
                status=MachineStatus.IN_USE,
            ),
        ]
        db.add_all(machines)
        db.flush()

        machines_by_number = {machine.machine_number: machine for machine in machines}
        now = utcnow()
        db.add_all(
            [
                Cycle(
                    machine_id=machines_by_number["W-102"].id,
                    user_name="Alex Morgan",
                    start_time=now - timedelta(minutes=32),
                    duration_minutes=50,
                    status=CycleStatus.ACTIVE,
                ),
                Cycle(
                    machine_id=machines_by_number["D-102"].id,
                    user_name="Taylor Reed",
                    start_time=now - timedelta(minutes=38),
                    duration_minutes=45,
                    status=CycleStatus.ACTIVE,
                ),
                Cycle(
                    machine_id=machines_by_number["D-104"].id,
                    user_name="Morgan Lee",
                    start_time=now - timedelta(minutes=29),
                    duration_minutes=60,
                    status=CycleStatus.ACTIVE,
                ),
            ]
        )
        db.add_all(
            [
                Reservation(
                    machine_id=machines_by_number["W-102"].id,
                    user_name="Casey Park",
                ),
                Reservation(
                    machine_id=machines_by_number["W-102"].id,
                    user_name="Riley Chen",
                ),
                Reservation(
                    machine_id=machines_by_number["W-103"].id,
                    user_name="Jamie Davis",
                ),
                Reservation(
                    machine_id=machines_by_number["D-102"].id,
                    user_name="Jordan Kim",
                ),
            ]
        )
        db.commit()
