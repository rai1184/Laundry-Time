import os
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ.setdefault("DATABASE_URL", "sqlite+pysqlite:///:memory:")

from app.database import Base, get_db
from app.main import app
from app.models import Cycle, CycleStatus, Machine, MachineStatus, MachineType, Reservation

test_engine = create_engine(
    "sqlite+pysqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)


@event.listens_for(test_engine, "connect")
def enable_sqlite_foreign_keys(connection, _record):
    cursor = connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    expire_on_commit=False,
)


@pytest.fixture
def client():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    with TestingSessionLocal() as db:
        washer = Machine(
            machine_number="W-101",
            type=MachineType.WASHER,
            floor_number=1,
            status=MachineStatus.AVAILABLE,
        )
        running = Machine(
            machine_number="W-102",
            type=MachineType.WASHER,
            floor_number=1,
            status=MachineStatus.IN_USE,
        )
        maintenance = Machine(
            machine_number="D-101",
            type=MachineType.DRYER,
            floor_number=1,
            status=MachineStatus.MAINTENANCE,
        )
        db.add_all([washer, running, maintenance])
        db.flush()
        cycle = Cycle(
            machine_id=running.id,
            user_name="Alex Morgan",
            start_time=datetime.now(timezone.utc).replace(tzinfo=None)
            - timedelta(minutes=10),
            duration_minutes=30,
            status=CycleStatus.ACTIVE,
        )
        reservation = Reservation(
            machine_id=running.id,
            user_name="Casey Park",
        )
        db.add_all([cycle, reservation])
        db.commit()
        active_cycle_id = cycle.id
        existing_reservation_id = reservation.id

    def override_get_db():
        with TestingSessionLocal() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        test_client.active_cycle_id = active_cycle_id
        test_client.existing_reservation_id = existing_reservation_id
        yield test_client
    app.dependency_overrides.clear()
