CREATE DATABASE IF NOT EXISTS dorm_laundry_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE dorm_laundry_db;

CREATE TABLE IF NOT EXISTS machines (
    id INT AUTO_INCREMENT PRIMARY KEY,
    machine_number VARCHAR(10) NOT NULL UNIQUE,
    type ENUM('Washer', 'Dryer') NOT NULL,
    floor_number INT NOT NULL,
    status ENUM('Available', 'In Use', 'Maintenance') NOT NULL DEFAULT 'Available'
);

CREATE TABLE IF NOT EXISTS cycles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    machine_id INT NOT NULL,
    user_name VARCHAR(100) NOT NULL,
    start_time DATETIME NOT NULL,
    end_time DATETIME NULL,
    duration_minutes INT NOT NULL,
    status ENUM('Active', 'Completed') NOT NULL DEFAULT 'Active',
    CONSTRAINT cycles_duration_range CHECK (duration_minutes BETWEEN 1 AND 240),
    CONSTRAINT fk_cycles_machine
        FOREIGN KEY (machine_id) REFERENCES machines(id) ON DELETE CASCADE,
    INDEX idx_cycles_machine_status_start (machine_id, status, start_time)
);

CREATE TABLE IF NOT EXISTS reservations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    machine_id INT NOT NULL,
    user_name VARCHAR(100) NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_reservations_machine
        FOREIGN KEY (machine_id) REFERENCES machines(id) ON DELETE CASCADE,
    CONSTRAINT uq_reservations_machine_user UNIQUE (machine_id, user_name),
    INDEX idx_reservations_machine_queue (machine_id, created_at, id)
);
