def test_list_machines_includes_cycle_time_and_user_queue(client):
    response = client.get("/api/machines", params={"user_name": "Casey Park"})

    assert response.status_code == 200
    machines = {machine["machine_number"]: machine for machine in response.json()}
    assert machines["W-101"]["status"] == "Available"
    assert machines["W-102"]["remaining_minutes"] == 20
    assert machines["W-102"]["queue_count"] == 1
    assert machines["W-102"]["queue_position"] == 1
    assert machines["W-102"]["reservation_id"] == client.existing_reservation_id
    assert machines["D-101"]["status"] == "Maintenance"

    details = client.get("/api/machines/2")
    assert details.status_code == 200
    assert details.json()["cycles"][0]["id"] == client.active_cycle_id
    assert details.json()["reservations"][0]["user_name"] == "Casey Park"


def test_start_cycle_updates_available_machine_and_rejects_conflict(client):
    payload = {"machine_number": "W-101", "user_name": "Jamie Davis"}
    response = client.post("/api/cycles/start", json=payload)

    assert response.status_code == 201
    cycle = response.json()
    assert cycle["duration_minutes"] == 38
    assert cycle["status"] == "Active"

    machine = client.get("/api/machines").json()[0]
    assert machine["status"] == "In Use"
    assert machine["active_cycle_id"] == cycle["id"]

    conflict = client.post("/api/cycles/start", json=payload)
    assert conflict.status_code == 409


def test_complete_cycle_updates_cycle_and_machine(client):
    response = client.put(f"/api/cycles/complete/{client.active_cycle_id}")

    assert response.status_code == 200
    assert response.json()["status"] == "Completed"
    assert response.json()["end_time"] is not None

    machine = client.get("/api/machines").json()[1]
    assert machine["status"] == "Available"
    assert machine["active_cycle_id"] is None

    repeated = client.put(f"/api/cycles/complete/{client.active_cycle_id}")
    assert repeated.status_code == 409


def test_available_machine_is_reserved_for_the_next_person_in_queue(client):
    client.put(f"/api/cycles/complete/{client.active_cycle_id}")

    skipped = client.post(
        "/api/cycles/start",
        json={"machine_number": "W-102", "user_name": "Jamie Davis"},
    )
    assert skipped.status_code == 409

    next_person = client.post(
        "/api/cycles/start",
        json={"machine_number": "W-102", "user_name": "Casey Park"},
    )
    assert next_person.status_code == 201

    machine = client.get(
        "/api/machines",
        params={"user_name": "Casey Park"},
    ).json()[1]
    assert machine["status"] == "In Use"
    assert machine["queue_count"] == 0
    assert machine["reservation_id"] is None


def test_reservations_can_be_joined_and_left_by_their_owner(client):
    payload = {"machine_number": "W-102", "user_name": "Jamie Davis"}
    joined = client.post("/api/reservations", json=payload)

    assert joined.status_code == 201
    reservation_id = joined.json()["id"]

    queue = client.get("/api/machines", params={"user_name": "Jamie Davis"}).json()[1]
    assert queue["queue_count"] == 2
    assert queue["reservation_id"] == reservation_id

    duplicate = client.post("/api/reservations", json=payload)
    assert duplicate.status_code == 409

    left = client.delete(
        f"/api/reservations/{reservation_id}",
        params={"user_name": "Jamie Davis"},
    )
    assert left.status_code == 204

    queue_after_leave = client.get(
        "/api/machines",
        params={"user_name": "Jamie Davis"},
    ).json()[1]
    assert queue_after_leave["queue_count"] == 1
    assert queue_after_leave["reservation_id"] is None

    not_owner = client.delete(
        f"/api/reservations/{client.existing_reservation_id}",
        params={"user_name": "Jamie Davis"},
    )
    assert not_owner.status_code == 404


def test_invalid_machine_and_blank_names_are_rejected(client):
    missing = client.post(
        "/api/cycles/start",
        json={"machine_number": "W-999", "user_name": "Jamie Davis"},
    )
    assert missing.status_code == 404

    blank_name = client.post(
        "/api/cycles/start",
        json={"machine_number": "W-101", "user_name": "   "},
    )
    assert blank_name.status_code == 422
