USE dorm_laundry_db;

INSERT INTO machines (machine_number, type, floor_number, status)
SELECT machine_seed.machine_number, machine_seed.type, 1, machine_seed.status
FROM (
    SELECT 'W-101' AS machine_number, 'Washer' AS type, 'Available' AS status
    UNION ALL SELECT 'W-102', 'Washer', 'In Use'
    UNION ALL SELECT 'W-103', 'Washer', 'Available'
    UNION ALL SELECT 'W-104', 'Washer', 'Maintenance'
    UNION ALL SELECT 'D-101', 'Dryer', 'Available'
    UNION ALL SELECT 'D-102', 'Dryer', 'In Use'
    UNION ALL SELECT 'D-103', 'Dryer', 'Available'
    UNION ALL SELECT 'D-104', 'Dryer', 'In Use'
) AS machine_seed
WHERE NOT EXISTS (
    SELECT 1 FROM machines WHERE machine_number = machine_seed.machine_number
);

INSERT INTO cycles (machine_id, user_name, start_time, duration_minutes, status)
SELECT machine.id, 'Alex Morgan', UTC_TIMESTAMP() - INTERVAL 32 MINUTE, 50, 'Active'
FROM machines AS machine
WHERE machine.machine_number = 'W-102'
  AND NOT EXISTS (
      SELECT 1 FROM cycles WHERE machine_id = machine.id
  );

INSERT INTO cycles (machine_id, user_name, start_time, duration_minutes, status)
SELECT machine.id, 'Taylor Reed', UTC_TIMESTAMP() - INTERVAL 38 MINUTE, 45, 'Active'
FROM machines AS machine
WHERE machine.machine_number = 'D-102'
  AND NOT EXISTS (
      SELECT 1 FROM cycles WHERE machine_id = machine.id
  );

INSERT INTO cycles (machine_id, user_name, start_time, duration_minutes, status)
SELECT machine.id, 'Morgan Lee', UTC_TIMESTAMP() - INTERVAL 29 MINUTE, 60, 'Active'
FROM machines AS machine
WHERE machine.machine_number = 'D-104'
  AND NOT EXISTS (
      SELECT 1 FROM cycles WHERE machine_id = machine.id
  );

INSERT INTO reservations (machine_id, user_name)
SELECT machine.id, reservation_seed.user_name
FROM (
    SELECT 'W-102' AS machine_number, 'Casey Park' AS user_name
    UNION ALL SELECT 'W-102', 'Riley Chen'
    UNION ALL SELECT 'W-103', 'Jamie Davis'
    UNION ALL SELECT 'D-102', 'Jordan Kim'
) AS reservation_seed
JOIN machines AS machine ON machine.machine_number = reservation_seed.machine_number
WHERE NOT EXISTS (
    SELECT 1
    FROM reservations
    WHERE machine_id = machine.id AND user_name = reservation_seed.user_name
);
