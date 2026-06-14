-- ============================================================
-- RIDE BOOKING & FLEET MANAGEMENT SYSTEM
-- schema.sql — Database Schema
-- ============================================================

CREATE DATABASE IF NOT EXISTS ride_fleet_db;
USE ride_fleet_db;

-- Drop tables in reverse dependency order
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS routes;
DROP TABLE IF EXISTS vehicles;
DROP TABLE IF EXISTS vehicle_types;
DROP TABLE IF EXISTS drivers;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS locations;
DROP TABLE IF EXISTS system_logs;

-- ─────────────────────────────────────────
-- TABLE 1: locations
-- ─────────────────────────────────────────
CREATE TABLE locations (
    location_id   INT AUTO_INCREMENT PRIMARY KEY,
    city          VARCHAR(100) NOT NULL,
    area          VARCHAR(150) NOT NULL,
    latitude      DECIMAL(9,6),
    longitude     DECIMAL(9,6),
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────
-- TABLE 2: customers
-- ─────────────────────────────────────────
CREATE TABLE customers (
    customer_id   INT AUTO_INCREMENT PRIMARY KEY,
    full_name     VARCHAR(150) NOT NULL,
    email         VARCHAR(150) UNIQUE NOT NULL,
    phone         VARCHAR(20) NOT NULL,
    cnic          VARCHAR(15) UNIQUE,
    address       TEXT,
    rating        DECIMAL(3,2) DEFAULT 5.00,
    total_rides   INT DEFAULT 0,
    wallet_balance DECIMAL(10,2) DEFAULT 0.00,
    is_active     BOOLEAN DEFAULT TRUE,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────
-- TABLE 3: drivers
-- ─────────────────────────────────────────
CREATE TABLE drivers (
    driver_id     INT AUTO_INCREMENT PRIMARY KEY,
    full_name     VARCHAR(150) NOT NULL,
    email         VARCHAR(150) UNIQUE NOT NULL,
    phone         VARCHAR(20) NOT NULL,
    cnic          VARCHAR(15) UNIQUE NOT NULL,
    license_no    VARCHAR(50) UNIQUE NOT NULL,
    rating        DECIMAL(3,2) DEFAULT 5.00,
    total_trips   INT DEFAULT 0,
    total_earnings DECIMAL(12,2) DEFAULT 0.00,
    status        ENUM('available','on_trip','offline') DEFAULT 'offline',
    is_active     BOOLEAN DEFAULT TRUE,
    current_location_id INT,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (current_location_id) REFERENCES locations(location_id)
);

-- ─────────────────────────────────────────
-- TABLE 4: vehicle_types
-- ─────────────────────────────────────────
CREATE TABLE vehicle_types (
    type_id       INT AUTO_INCREMENT PRIMARY KEY,
    type_name     VARCHAR(50) NOT NULL,        -- e.g. Bike, Car, Van, AC Car
    base_fare     DECIMAL(8,2) NOT NULL,
    per_km_rate   DECIMAL(8,2) NOT NULL,
    capacity      INT NOT NULL,
    description   TEXT
);

-- ─────────────────────────────────────────
-- TABLE 5: vehicles
-- ─────────────────────────────────────────
CREATE TABLE vehicles (
    vehicle_id    INT AUTO_INCREMENT PRIMARY KEY,
    driver_id     INT NOT NULL,
    type_id       INT NOT NULL,
    make          VARCHAR(50) NOT NULL,         -- e.g. Toyota
    model         VARCHAR(50) NOT NULL,         -- e.g. Corolla
    year          YEAR NOT NULL,
    plate_no      VARCHAR(20) UNIQUE NOT NULL,
    color         VARCHAR(30),
    status        ENUM('active','maintenance','retired') DEFAULT 'active',
    last_service  DATE,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (driver_id) REFERENCES drivers(driver_id),
    FOREIGN KEY (type_id)   REFERENCES vehicle_types(type_id)
);

-- ─────────────────────────────────────────
-- TABLE 6: routes
-- ─────────────────────────────────────────
CREATE TABLE routes (
    route_id         INT AUTO_INCREMENT PRIMARY KEY,
    pickup_location_id  INT NOT NULL,
    dropoff_location_id INT NOT NULL,
    distance_km      DECIMAL(8,2) NOT NULL,
    estimated_time   INT NOT NULL,             -- minutes
    FOREIGN KEY (pickup_location_id)  REFERENCES locations(location_id),
    FOREIGN KEY (dropoff_location_id) REFERENCES locations(location_id)
);

-- ─────────────────────────────────────────
-- TABLE 7: bookings
-- ─────────────────────────────────────────
CREATE TABLE bookings (
    booking_id    INT AUTO_INCREMENT PRIMARY KEY,
    customer_id   INT NOT NULL,
    driver_id     INT,
    vehicle_id    INT,
    route_id      INT NOT NULL,
    type_id       INT NOT NULL,
    booking_time  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    pickup_time   TIMESTAMP NULL,
    dropoff_time  TIMESTAMP NULL,
    fare          DECIMAL(10,2),
    status        ENUM('pending','confirmed','in_progress','completed','cancelled') DEFAULT 'pending',
    cancel_reason TEXT,
    notes         TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (driver_id)   REFERENCES drivers(driver_id),
    FOREIGN KEY (vehicle_id)  REFERENCES vehicles(vehicle_id),
    FOREIGN KEY (route_id)    REFERENCES routes(route_id),
    FOREIGN KEY (type_id)     REFERENCES vehicle_types(type_id)
);

-- ─────────────────────────────────────────
-- TABLE 8: payments
-- ─────────────────────────────────────────
CREATE TABLE payments (
    payment_id    INT AUTO_INCREMENT PRIMARY KEY,
    booking_id    INT UNIQUE NOT NULL,
    amount        DECIMAL(10,2) NOT NULL,
    method        ENUM('cash','wallet','card','jazzcash','easypaisa') DEFAULT 'cash',
    status        ENUM('pending','completed','refunded','failed') DEFAULT 'pending',
    transaction_ref VARCHAR(100),
    paid_at       TIMESTAMP NULL,
    FOREIGN KEY (booking_id) REFERENCES bookings(booking_id)
);

-- ─────────────────────────────────────────
-- TABLE 9: system_logs
-- ─────────────────────────────────────────
CREATE TABLE system_logs (
    log_id        INT AUTO_INCREMENT PRIMARY KEY,
    entity_type   VARCHAR(50),   -- 'booking', 'driver', 'vehicle', etc.
    entity_id     INT,
    action        VARCHAR(100),
    description   TEXT,
    logged_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


USE ride_fleet_db;

DROP TABLE IF EXISTS users;

CREATE TABLE users (
    user_id       INT AUTO_INCREMENT PRIMARY KEY,
    full_name     VARCHAR(150) NOT NULL,
    email         VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role          ENUM('admin','driver','customer') NOT NULL,
    linked_id     INT DEFAULT NULL,
    is_active     BOOLEAN DEFAULT TRUE,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

USE ride_fleet_db;

-- Step 1: First drop the foreign key constraint from wallet_transactions
ALTER TABLE wallet_transactions DROP FOREIGN KEY wallet_transactions_ibfk_1;

-- Step 2: Now drop the wallets table
DROP TABLE IF EXISTS wallets;

-- Step 3: Drop old wallet_transactions table
DROP TABLE IF EXISTS wallet_transactions;

-- Step 4: Create NEW wallet_transactions table (without wallet_id)
CREATE TABLE wallet_transactions (
    txn_id        INT AUTO_INCREMENT PRIMARY KEY,
    customer_id   INT NOT NULL,
    amount        DECIMAL(10,2) NOT NULL,
    type          ENUM('topup','deduct','refund') NOT NULL,
    description   TEXT,
    booking_id    INT NULL,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (booking_id)  REFERENCES bookings(booking_id)
);

-- Step 5: Verify everything is clean
SHOW TABLES LIKE '%wallet%';

-- ============================================================
-- STORED PROCEDURES
-- ============================================================

DELIMITER $$

CREATE PROCEDURE BookRide(
    IN p_customer_id INT,
    IN p_route_id    INT,
    IN p_type_id     INT,
    OUT p_booking_id INT,
    OUT p_fare       DECIMAL(10,2)
)
BEGIN
    DECLARE v_base_fare    DECIMAL(8,2);
    DECLARE v_per_km       DECIMAL(8,2);
    DECLARE v_distance_km  DECIMAL(8,2);

    SELECT vt.base_fare, vt.per_km_rate, r.distance_km
    INTO   v_base_fare, v_per_km, v_distance_km
    FROM   vehicle_types vt
    JOIN   routes r ON r.route_id = p_route_id
    WHERE  vt.type_id = p_type_id;

    SET p_fare = v_base_fare + (v_per_km * v_distance_km);

    INSERT INTO bookings (customer_id, route_id, type_id, fare, status)
    VALUES (p_customer_id, p_route_id, p_type_id, p_fare, 'pending');

    SET p_booking_id = LAST_INSERT_ID();

    INSERT INTO payments (booking_id, amount, status)
    VALUES (p_booking_id, p_fare, 'pending');

    INSERT INTO system_logs (entity_type, entity_id, action, description)
    VALUES ('booking', p_booking_id, 'CREATED', CONCAT('Booking created for customer ', p_customer_id));
END$$

CREATE PROCEDURE AssignDriver(
    IN p_booking_id INT,
    IN p_driver_id  INT,
    IN p_vehicle_id INT
)
BEGIN
    UPDATE bookings
    SET driver_id = p_driver_id, vehicle_id = p_vehicle_id, status = 'confirmed'
    WHERE booking_id = p_booking_id;

    UPDATE drivers SET status = 'on_trip' WHERE driver_id = p_driver_id;

    INSERT INTO system_logs (entity_type, entity_id, action, description)
    VALUES ('booking', p_booking_id, 'DRIVER_ASSIGNED', CONCAT('Driver ', p_driver_id, ' assigned'));
END$$

CREATE PROCEDURE CompleteRide(IN p_booking_id INT, IN p_method VARCHAR(20))
BEGIN
    DECLARE v_driver_id INT;
    DECLARE v_fare      DECIMAL(10,2);

    SELECT driver_id, fare INTO v_driver_id, v_fare
    FROM bookings WHERE booking_id = p_booking_id;

    UPDATE bookings
    SET status = 'completed', dropoff_time = NOW()
    WHERE booking_id = p_booking_id;

    UPDATE payments
    SET status = 'completed', method = p_method, paid_at = NOW()
    WHERE booking_id = p_booking_id;

    UPDATE drivers
    SET status = 'available',
        total_trips = total_trips + 1,
        total_earnings = total_earnings + v_fare
    WHERE driver_id = v_driver_id;

    UPDATE customers
    SET total_rides = total_rides + 1
    WHERE customer_id = (SELECT customer_id FROM bookings WHERE booking_id = p_booking_id);

    INSERT INTO system_logs (entity_type, entity_id, action, description)
    VALUES ('booking', p_booking_id, 'COMPLETED', CONCAT('Ride completed. Fare: ', v_fare));
END$$

CREATE PROCEDURE CancelBooking(IN p_booking_id INT, IN p_reason TEXT)
BEGIN
    DECLARE v_driver_id INT;

    SELECT driver_id INTO v_driver_id FROM bookings WHERE booking_id = p_booking_id;

    UPDATE bookings
    SET status = 'cancelled', cancel_reason = p_reason
    WHERE booking_id = p_booking_id AND status IN ('pending','confirmed');

    IF v_driver_id IS NOT NULL THEN
        UPDATE drivers SET status = 'available' WHERE driver_id = v_driver_id;
    END IF;

    UPDATE payments SET status = 'refunded' WHERE booking_id = p_booking_id;

    INSERT INTO system_logs (entity_type, entity_id, action, description)
    VALUES ('booking', p_booking_id, 'CANCELLED', p_reason);
END$$

CREATE PROCEDURE GetDriverEarnings(IN p_driver_id INT)
BEGIN
    SELECT
        d.full_name,
        COUNT(b.booking_id)   AS total_trips,
        SUM(b.fare)           AS total_earned,
        AVG(b.fare)           AS avg_fare,
        MIN(b.booking_time)   AS first_trip,
        MAX(b.booking_time)   AS last_trip
    FROM drivers d
    LEFT JOIN bookings b ON b.driver_id = p_driver_id AND b.status = 'completed'
    WHERE d.driver_id = p_driver_id
    GROUP BY d.driver_id, d.full_name;
END$$

DELIMITER ;

USE ride_fleet_db;

DROP PROCEDURE IF EXISTS TopUpWallet;

DELIMITER $$

CREATE PROCEDURE TopUpWallet(
    IN p_customer_id INT,
    IN p_amount      DECIMAL(10,2),
    IN p_description TEXT
)
BEGIN
    -- Add money to customer's wallet
    UPDATE customers 
    SET wallet_balance = wallet_balance + p_amount 
    WHERE customer_id = p_customer_id;

    -- Record the transaction
    INSERT INTO wallet_transactions (customer_id, amount, type, description)
    VALUES (p_customer_id, p_amount, 'topup', p_description);

    -- Log the action
    INSERT INTO system_logs (entity_type, entity_id, action, description)
    VALUES ('wallet', p_customer_id, 'TOPUP', CONCAT('PKR ', p_amount, ' added to wallet'));
END$$

DELIMITER ;

DROP PROCEDURE IF EXISTS PayWithWallet;

DELIMITER $$

CREATE PROCEDURE PayWithWallet(
    IN p_booking_id  INT,
    IN p_customer_id INT
)
BEGIN
    DECLARE v_fare DECIMAL(10,2);

    -- Get booking fare
    SELECT fare INTO v_fare 
    FROM bookings 
    WHERE booking_id = p_booking_id;

    -- Deduct from wallet
    UPDATE customers 
    SET wallet_balance = wallet_balance - v_fare 
    WHERE customer_id = p_customer_id;

    -- Record transaction
    INSERT INTO wallet_transactions (customer_id, amount, type, description, booking_id)
    VALUES (p_customer_id, v_fare, 'deduct', 
            CONCAT('Payment for booking #', p_booking_id), p_booking_id);

    -- Update payment status
    UPDATE payments 
    SET status = 'completed', method = 'wallet', paid_at = NOW()
    WHERE booking_id = p_booking_id;

    -- Complete the booking
    UPDATE bookings 
    SET status = 'completed', dropoff_time = NOW()
    WHERE booking_id = p_booking_id;
END$$

DELIMITER ;

DROP PROCEDURE IF EXISTS CustomerPayRide;

DELIMITER $$

CREATE PROCEDURE CustomerPayRide(
    IN p_booking_id  INT,
    IN p_customer_id INT,
    IN p_method      VARCHAR(20)
)
BEGIN
    DECLARE v_fare DECIMAL(10,2);

    SELECT fare INTO v_fare 
    FROM bookings 
    WHERE booking_id = p_booking_id;

    IF p_method = 'wallet' THEN
        CALL PayWithWallet(p_booking_id, p_customer_id);
    ELSE
        UPDATE payments 
        SET status = 'completed', method = p_method, paid_at = NOW()
        WHERE booking_id = p_booking_id;

        UPDATE bookings 
        SET status = 'completed', dropoff_time = NOW()
        WHERE booking_id = p_booking_id;
    END IF;

    INSERT INTO system_logs (entity_type, entity_id, action, description)
    VALUES ('payment', p_booking_id, 'CUSTOMER_PAID',
            CONCAT('PKR ', v_fare, ' paid via ', p_method));
END$$

DELIMITER ;

SHOW PROCEDURE STATUS WHERE Db = 'ride_fleet_db';

-- ============================================================
-- TRIGGERS
-- ============================================================

DELIMITER $$

CREATE TRIGGER trg_booking_in_progress
BEFORE UPDATE ON bookings
FOR EACH ROW
BEGIN
    IF NEW.status = 'in_progress' AND OLD.status = 'confirmed' THEN
        SET NEW.pickup_time = NOW();
    END IF;
END$$

CREATE TRIGGER trg_vehicle_status_log
AFTER UPDATE ON vehicles
FOR EACH ROW
BEGIN
    IF NEW.status <> OLD.status THEN
        INSERT INTO system_logs (entity_type, entity_id, action, description)
        VALUES ('vehicle', NEW.vehicle_id, 'STATUS_CHANGE',
                CONCAT('Vehicle status: ', OLD.status, ' → ', NEW.status));
    END IF;
END$$

CREATE TRIGGER trg_prevent_driver_double_booking
BEFORE INSERT ON bookings
FOR EACH ROW
BEGIN
    IF NEW.driver_id IS NOT NULL THEN
        IF (SELECT status FROM drivers WHERE driver_id = NEW.driver_id) = 'on_trip' THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Driver is already on a trip.';
        END IF;
    END IF;
END$$

CREATE TRIGGER trg_vehicle_maintenance
AFTER UPDATE ON vehicles
FOR EACH ROW
BEGIN
    IF NEW.status = 'maintenance' AND OLD.status = 'active' THEN
        UPDATE drivers SET status = 'offline' WHERE driver_id = NEW.driver_id;
    END IF;
END$$

DELIMITER ;

-- ============================================================
-- VIEWS
-- ============================================================

-- View 1: Active bookings with full details
CREATE OR REPLACE VIEW ActiveBookingsView AS
SELECT
    b.booking_id,
    c.full_name   AS customer_name,
    c.phone       AS customer_phone,
    d.full_name   AS driver_name,
    d.phone       AS driver_phone,
    vt.type_name,
    v.plate_no,
    CONCAT(lp.area, ', ', lp.city) AS pickup_location,
    CONCAT(ld.area, ', ', ld.city) AS dropoff_location,
    r.distance_km,
    b.fare,
    b.status,
    b.booking_time
FROM bookings b
JOIN customers c    ON c.customer_id = b.customer_id
LEFT JOIN drivers d ON d.driver_id   = b.driver_id
LEFT JOIN vehicles v ON v.vehicle_id = b.vehicle_id
JOIN vehicle_types vt ON vt.type_id  = b.type_id
JOIN routes r        ON r.route_id   = b.route_id
JOIN locations lp    ON lp.location_id = r.pickup_location_id
JOIN locations ld    ON ld.location_id = r.dropoff_location_id
WHERE b.status NOT IN ('completed','cancelled');

-- View 2: Driver earnings summary
CREATE OR REPLACE VIEW DriverEarningsView AS
SELECT
    d.driver_id,
    d.full_name,
    d.phone,
    d.rating,
    d.status,
    COUNT(b.booking_id)       AS completed_trips,
    COALESCE(SUM(b.fare), 0)  AS total_earnings,
    COALESCE(AVG(b.fare), 0)  AS avg_fare_per_trip
FROM drivers d
LEFT JOIN bookings b ON b.driver_id = d.driver_id AND b.status = 'completed'
GROUP BY d.driver_id, d.full_name, d.phone, d.rating, d.status;

-- View 3: Revenue by vehicle type
CREATE OR REPLACE VIEW RevenueByTypeView AS
SELECT
    vt.type_name,
    COUNT(b.booking_id)      AS total_bookings,
    SUM(b.fare)              AS total_revenue,
    AVG(b.fare)              AS avg_fare
FROM vehicle_types vt
JOIN bookings b ON b.type_id = vt.type_id AND b.status = 'completed'
GROUP BY vt.type_id, vt.type_name;

-- View 4: Customer ride history
CREATE OR REPLACE VIEW CustomerRideHistoryView AS
SELECT
    c.customer_id,
    c.full_name,
    c.total_rides,
    b.booking_id,
    b.fare,
    b.status,
    b.booking_time,
    vt.type_name,
    CONCAT(lp.area, ', ', lp.city) AS pickup,
    CONCAT(ld.area, ', ', ld.city) AS dropoff
FROM customers c
JOIN bookings b  ON b.customer_id = c.customer_id
JOIN vehicle_types vt ON vt.type_id = b.type_id
JOIN routes r    ON r.route_id = b.route_id
JOIN locations lp ON lp.location_id = r.pickup_location_id
JOIN locations ld ON ld.location_id = r.dropoff_location_id;



USE ride_fleet_db;

-- ─────────────────────────────────────────
-- 1. ADD TRUCK & TAXI to vehicle_types
-- ─────────────────────────────────────────
INSERT INTO vehicle_types (type_name, base_fare, per_km_rate, capacity, description) VALUES
('Taxi',  100.00, 18.00, 4, 'Standard taxi service with metered fare'),
('Truck', 500.00, 60.00, 1, 'Heavy goods transport for cargo/shifting');

-- ─────────────────────────────────────────
-- 2. UPGRADE bookings table for scheduled rides
-- ─────────────────────────────────────────
ALTER TABLE bookings
    ADD COLUMN booking_type     ENUM('instant','scheduled') DEFAULT 'instant' AFTER type_id,
    ADD COLUMN scheduled_pickup DATETIME NULL AFTER booking_type,
    ADD COLUMN scheduled_dropoff DATETIME NULL AFTER scheduled_pickup,
    ADD COLUMN driver_response  ENUM('pending','accepted','rejected') DEFAULT 'pending' AFTER scheduled_dropoff,
    ADD COLUMN response_time    DATETIME NULL AFTER driver_response;

-- Update existing bookings to instant
UPDATE bookings SET booking_type = 'instant', driver_response = 'accepted' WHERE status = 'completed';
UPDATE bookings SET booking_type = 'instant', driver_response = 'pending'  WHERE status = 'pending';

-- ─────────────────────────────────────────
-- 3. REVIEWS & RATINGS table
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS reviews (
    review_id    INT AUTO_INCREMENT PRIMARY KEY,
    booking_id   INT UNIQUE NOT NULL,
    customer_id  INT NOT NULL,
    driver_id    INT NOT NULL,
    rating       TINYINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment      TEXT,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (booking_id)  REFERENCES bookings(booking_id),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (driver_id)   REFERENCES drivers(driver_id)
);

-- ─────────────────────────────────────────
-- 4. SEARCH LOG table (track searches)
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS search_logs (
    search_id    INT AUTO_INCREMENT PRIMARY KEY,
    customer_id  INT,
    vehicle_type VARCHAR(50),
    location_id  INT,
    search_time  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    results_found INT DEFAULT 0
);

-- ─────────────────────────────────────────
-- 5. STORED PROCEDURE: Schedule a ride
-- ─────────────────────────────────────────
DROP PROCEDURE IF EXISTS ScheduleRide;
DELIMITER $$
CREATE PROCEDURE ScheduleRide(
    IN  p_customer_id       INT,
    IN  p_route_id          INT,
    IN  p_type_id           INT,
    IN  p_scheduled_pickup  DATETIME,
    IN  p_scheduled_dropoff DATETIME,
    OUT p_booking_id        INT,
    OUT p_fare              DECIMAL(10,2)
)
BEGIN
    DECLARE v_base_fare   DECIMAL(8,2);
    DECLARE v_per_km      DECIMAL(8,2);
    DECLARE v_distance_km DECIMAL(8,2);
    DECLARE v_conflict    INT DEFAULT 0;

    -- Check if customer has a conflicting scheduled booking
    SELECT COUNT(*) INTO v_conflict
    FROM bookings
    WHERE customer_id = p_customer_id
      AND booking_type = 'scheduled'
      AND status NOT IN ('completed','cancelled')
      AND scheduled_pickup < p_scheduled_dropoff
      AND scheduled_dropoff > p_scheduled_pickup;

    IF v_conflict > 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'You already have a booking during this time slot.';
    END IF;

    -- Calculate fare
    SELECT vt.base_fare, vt.per_km_rate, r.distance_km
    INTO   v_base_fare, v_per_km, v_distance_km
    FROM   vehicle_types vt
    JOIN   routes r ON r.route_id = p_route_id
    WHERE  vt.type_id = p_type_id;

    SET p_fare = v_base_fare + (v_per_km * v_distance_km);

    -- Insert booking
    INSERT INTO bookings
        (customer_id, route_id, type_id, booking_type, scheduled_pickup, scheduled_dropoff, fare, status, driver_response)
    VALUES
        (p_customer_id, p_route_id, p_type_id, 'scheduled', p_scheduled_pickup, p_scheduled_dropoff, p_fare, 'pending', 'pending');

    SET p_booking_id = LAST_INSERT_ID();

    -- Insert pending payment
    INSERT INTO payments (booking_id, amount, status)
    VALUES (p_booking_id, p_fare, 'pending');

    INSERT INTO system_logs (entity_type, entity_id, action, description)
    VALUES ('booking', p_booking_id, 'SCHEDULED',
            CONCAT('Scheduled ride for ', p_scheduled_pickup));
END$$
DELIMITER ;

-- ─────────────────────────────────────────
-- 6. STORED PROCEDURE: Driver responds to scheduled ride
-- ─────────────────────────────────────────
DROP PROCEDURE IF EXISTS RespondToRide;
DELIMITER $$

CREATE PROCEDURE RespondToRide(
    IN p_booking_id  INT,
    IN p_driver_id   INT,
    IN p_vehicle_id  INT,
    IN p_response    VARCHAR(10)
)
BEGIN
    -- DECLARE variables FIRST
    DECLARE v_pickup   DATETIME;
    DECLARE v_dropoff  DATETIME;
    DECLARE v_conflict INT DEFAULT 0;

    IF p_response = 'accepted' THEN

        -- Get booking timings
        SELECT scheduled_pickup, scheduled_dropoff
        INTO v_pickup, v_dropoff
        FROM bookings
        WHERE booking_id = p_booking_id;

        -- Check conflicting bookings
        SELECT COUNT(*) INTO v_conflict
        FROM bookings
        WHERE driver_id = p_driver_id
          AND status NOT IN ('completed','cancelled')
          AND scheduled_pickup  < v_dropoff
          AND scheduled_dropoff > v_pickup;

        IF v_conflict > 0 THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'You have a conflicting booking at this time.';
        END IF;

        UPDATE bookings
        SET driver_id = p_driver_id,
            vehicle_id = p_vehicle_id,
            driver_response = 'accepted',
            response_time = NOW(),
            status = 'confirmed'
        WHERE booking_id = p_booking_id;

        UPDATE drivers
        SET status = 'available'
        WHERE driver_id = p_driver_id;

        INSERT INTO system_logs (
            entity_type,
            entity_id,
            action,
            description
        )
        VALUES (
            'booking',
            p_booking_id,
            'DRIVER_ACCEPTED',
            CONCAT('Driver ', p_driver_id, ' accepted scheduled ride')
        );

    ELSE

        UPDATE bookings
        SET driver_response = 'rejected',
            response_time = NOW()
        WHERE booking_id = p_booking_id;

        INSERT INTO system_logs (
            entity_type,
            entity_id,
            action,
            description
        )
        VALUES (
            'booking',
            p_booking_id,
            'DRIVER_REJECTED',
            CONCAT('Driver ', p_driver_id, ' rejected scheduled ride')
        );

    END IF;

END$$

DELIMITER ;

-- ─────────────────────────────────────────
-- 7. STORED PROCEDURE: Submit review
-- ─────────────────────────────────────────
DROP PROCEDURE IF EXISTS SubmitReview;
DELIMITER $$
CREATE PROCEDURE SubmitReview(
    IN p_booking_id  INT,
    IN p_customer_id INT,
    IN p_driver_id   INT,
    IN p_rating      TINYINT,
    IN p_comment     TEXT
)
BEGIN
    DECLARE v_status VARCHAR(20);
    DECLARE v_exists INT DEFAULT 0;

    -- Only allow review for completed rides
    SELECT status INTO v_status FROM bookings WHERE booking_id = p_booking_id;
    IF v_status != 'completed' THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'You can only review completed rides.';
    END IF;

    -- Check not already reviewed
    SELECT COUNT(*) INTO v_exists FROM reviews WHERE booking_id = p_booking_id;
    IF v_exists > 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'You have already reviewed this ride.';
    END IF;

    INSERT INTO reviews (booking_id, customer_id, driver_id, rating, comment)
    VALUES (p_booking_id, p_customer_id, p_driver_id, p_rating, p_comment);

    -- Update driver's average rating
    UPDATE drivers
    SET rating = (
        SELECT ROUND(AVG(rating), 2) FROM reviews WHERE driver_id = p_driver_id
    )
    WHERE driver_id = p_driver_id;

    INSERT INTO system_logs (entity_type, entity_id, action, description)
    VALUES ('review', p_booking_id, 'REVIEW_SUBMITTED',
            CONCAT('Rating: ', p_rating, ' stars'));
END$$
DELIMITER ;

-- ─────────────────────────────────────────
-- 8. TRIGGER: Auto-reject if driver already accepted another
-- ─────────────────────────────────────────
DROP TRIGGER IF EXISTS trg_auto_reject_conflict;
DELIMITER $$
CREATE TRIGGER trg_auto_reject_conflict
AFTER UPDATE ON bookings
FOR EACH ROW
BEGIN
    IF NEW.driver_response = 'accepted' AND OLD.driver_response = 'pending' THEN
        -- Log the acceptance
        INSERT INTO system_logs (entity_type, entity_id, action, description)
        VALUES ('booking', NEW.booking_id, 'AUTO_CONFIRMED', 'Booking auto-confirmed after driver accepted');
    END IF;
END$$
DELIMITER ;

-- ─────────────────────────────────────────
-- 9. VIEWS: Scheduled rides, Reviews summary
-- ─────────────────────────────────────────

-- Scheduled rides awaiting driver response
CREATE OR REPLACE VIEW PendingScheduledRidesView AS
SELECT
    b.booking_id,
    c.full_name   AS customer_name,
    c.phone       AS customer_phone,
    vt.type_name,
    lp.area       AS pickup_area,
    ld.area       AS dropoff_area,
    r.distance_km,
    b.fare,
    b.scheduled_pickup,
    b.scheduled_dropoff,
    b.driver_response,
    b.booking_time
FROM bookings b
JOIN customers c     ON c.customer_id   = b.customer_id
JOIN vehicle_types vt ON vt.type_id    = b.type_id
JOIN routes r         ON r.route_id    = b.route_id
JOIN locations lp     ON lp.location_id = r.pickup_location_id
JOIN locations ld     ON ld.location_id = r.dropoff_location_id
WHERE b.booking_type = 'scheduled'
  AND b.driver_response = 'pending'
  AND b.status NOT IN ('cancelled','completed');

-- Driver ratings summary view
CREATE OR REPLACE VIEW DriverRatingsView AS
SELECT
    d.driver_id,
    d.full_name,
    d.phone,
    d.rating          AS current_rating,
    COUNT(rv.review_id) AS total_reviews,
    COALESCE(AVG(rv.rating), 0) AS avg_rating,
    SUM(CASE WHEN rv.rating = 5 THEN 1 ELSE 0 END) AS five_star,
    SUM(CASE WHEN rv.rating = 4 THEN 1 ELSE 0 END) AS four_star,
    SUM(CASE WHEN rv.rating <= 3 THEN 1 ELSE 0 END) AS low_star
FROM drivers d
LEFT JOIN reviews rv ON rv.driver_id = d.driver_id
GROUP BY d.driver_id, d.full_name, d.phone, d.rating;

-- Available vehicles search view
CREATE OR REPLACE VIEW AvailableVehiclesView AS
SELECT
    v.vehicle_id,
    v.make, v.model, v.year, v.plate_no, v.color,
    vt.type_name, vt.base_fare, vt.per_km_rate, vt.capacity,
    d.driver_id, d.full_name AS driver_name,
    d.phone AS driver_phone, d.rating AS driver_rating,
    l.area AS driver_location, l.city AS driver_city
FROM vehicles v
JOIN vehicle_types vt ON vt.type_id   = v.type_id
JOIN drivers d         ON d.driver_id  = v.driver_id
JOIN locations l       ON l.location_id = d.current_location_id
WHERE v.status  = 'active'
  AND d.status  = 'available'
  AND d.is_active = TRUE;

-- Sample reviews data
INSERT INTO reviews (booking_id, customer_id, driver_id, rating, comment) VALUES
(1,  1, 1, 5, 'Excellent driver! Very punctual and professional.'),
(2,  2, 2, 4, 'Good ride, comfortable and safe.'),
(3,  3, 4, 3, 'Average experience, driver was late.'),
(4,  4, 5, 5, 'Amazing service! Will book again.'),
(5,  5, 6, 4, 'Smooth ride, good driver.'),
(6,  6, 7, 5, 'Very professional and friendly driver.'),
(8,  8, 1, 5, 'Always a great experience with this driver!'),
(9,  9, 2, 4, 'Good service overall.'),
(10,10, 5, 5, 'Best driver in the fleet!');

-- Update driver ratings based on reviews
UPDATE drivers d
SET rating = (
    SELECT ROUND(AVG(r.rating), 2)
    FROM reviews r WHERE r.driver_id = d.driver_id
)
WHERE EXISTS (SELECT 1 FROM reviews r WHERE r.driver_id = d.driver_id);

USE ride_fleet_db;

-- Add verification columns to drivers table (if not exists)
ALTER TABLE drivers ADD COLUMN verified ENUM('pending','approved','rejected') DEFAULT 'pending';
ALTER TABLE drivers ADD COLUMN rejection_note TEXT NULL;
ALTER TABLE drivers ADD COLUMN submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP;
UPDATE drivers SET verified = 'approved' WHERE verified IS NULL;

-- Update existing drivers (keep them approved)
UPDATE drivers SET verified = 'approved' WHERE verified IS NULL;

-- Check columns
DESCRIBE drivers;

USE ride_fleet_db;

-- Make sure users table exists
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('admin','driver','customer') NOT NULL,
    linked_id INT DEFAULT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Delete existing admin
DELETE FROM users WHERE role = 'admin';

-- Insert new admin (password: admin123)
INSERT INTO users (full_name, email, password_hash, role, linked_id, is_active) 
VALUES (
    'Administrator', 
    'admin@example.com', 
    'pbkdf2:sha256:600000$9k6hYlP4XFmjT6Ln$26b8c7c5d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b', 
    'admin', 
    NULL, 
    TRUE
);

USE ride_fleet_db;

-- Delete existing admin
DELETE FROM users WHERE email = 'admin@example.com';

-- Insert admin with your hash
INSERT INTO users (full_name, email, password_hash, role, is_active) 
VALUES (
    'Administrator', 
    'admin@example.com', 
    'scrypt:32768:8:1$8tXAdzI8FOyMSFhG$24dd65005893217a35d4d4e7558f7ff74e1e78a987e61ce6ee4c5e7c90fb66aec40ab553c8b3cd65e413ebd17766c2a3dc63814150b0957b9e7d27fb5e31a89b',
    'admin', 
    TRUE
);

-- Verify
SELECT user_id, full_name, email, role, is_active FROM users WHERE email = 'admin@example.com';

USE ride_fleet_db;

-- Drop if exists (to start fresh)
DROP TABLE IF EXISTS fare_negotiations;

-- Create table
CREATE TABLE fare_negotiations (
    negotiation_id  INT AUTO_INCREMENT PRIMARY KEY,
    booking_id      INT NOT NULL,
    driver_id       INT NOT NULL,
    offered_by      ENUM('customer','driver') NOT NULL,
    offered_fare    DECIMAL(10,2) NOT NULL,
    status          ENUM('pending','accepted','rejected','countered') DEFAULT 'pending',
    note            TEXT,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (booking_id) REFERENCES bookings(booking_id),
    FOREIGN KEY (driver_id)  REFERENCES drivers(driver_id)
);

-- Create index for faster queries
CREATE INDEX idx_negotiations_booking ON fare_negotiations(booking_id);
CREATE INDEX idx_negotiations_driver ON fare_negotiations(driver_id);
CREATE INDEX idx_negotiations_status ON fare_negotiations(status);

-- Verify
SELECT 'Table created successfully!' as status;
SHOW TABLES LIKE 'fare_negotiations';

USE ride_fleet_db;

-- Drop existing trigger if any
DROP TRIGGER IF EXISTS trg_prevent_negative_wallet;

-- Create new trigger
DELIMITER $$

CREATE TRIGGER trg_prevent_negative_wallet
BEFORE UPDATE ON customers
FOR EACH ROW
BEGIN
    IF NEW.wallet_balance < 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Wallet balance cannot be negative';
    END IF;
END$$

DELIMITER ;

ALTER TABLE routes 
MODIFY COLUMN pickup_location_id INT NULL,
MODIFY COLUMN dropoff_location_id INT NULL;

-- Check driver status
SELECT driver_id, full_name, status, verified FROM drivers;

-- Make drivers available (if they are offline)
UPDATE drivers SET status = 'available' WHERE verified = 'approved';

-- Check if drivers have vehicles
SELECT d.driver_id, d.full_name, v.vehicle_id, v.type_id, vt.type_name
FROM drivers d
JOIN vehicles v ON v.driver_id = d.driver_id
JOIN vehicle_types vt ON vt.type_id = v.type_id
WHERE d.status = 'available' AND d.verified = 'approved';

-- Check available drivers
SELECT 
    d.driver_id, 
    d.full_name, 
    d.status, 
    d.verified,
    v.type_id,
    vt.type_name,
    v.status as vehicle_status
FROM drivers d
JOIN vehicles v ON v.driver_id = d.driver_id
JOIN vehicle_types vt ON vt.type_id = v.type_id
WHERE d.status = 'available' 
  AND d.verified = 'approved'
  AND v.status = 'active';
  
  -- Check current driver status
SELECT driver_id, full_name, status, verified FROM drivers;

-- Make driver available
UPDATE drivers SET status = 'available', verified = 'approved' WHERE driver_id = 1;

-- Verify
SELECT driver_id, full_name, status, verified FROM drivers;

-- Check which drivers have vehicles
SELECT 
    d.driver_id, 
    d.full_name, 
    v.vehicle_id,
    v.type_id,
    vt.type_name,
    v.status as vehicle_status
FROM drivers d
LEFT JOIN vehicles v ON v.driver_id = d.driver_id
LEFT JOIN vehicle_types vt ON vt.type_id = v.type_id
WHERE d.driver_id IN (1, 12);

-- Add a vehicle to Driver 12 (New Driver Test)
INSERT INTO vehicles (driver_id, type_id, make, model, year, plate_no, color, status)
VALUES (12, 1, 'Suzuki', 'Mehran', 2022, 'XYZ-789', 'Silver', 'active');
-- Check Driver 1's vehicles
SELECT * FROM vehicles WHERE driver_id = 1;

-- Make sure they are active
UPDATE vehicles SET status = 'active' WHERE driver_id = 1;

SELECT d.driver_id, d.full_name, v.type_id, vt.type_name
FROM drivers d
JOIN vehicles v ON v.driver_id = d.driver_id
JOIN vehicle_types vt ON vt.type_id = v.type_id
WHERE d.status = 'available' AND d.verified = 'approved';

-- Check all drivers with their vehicle types
SELECT 
    d.driver_id,
    d.full_name,
    d.status as driver_status,
    d.verified,
    v.vehicle_id,
    v.type_id,
    vt.type_name,
    v.status as vehicle_status
FROM drivers d
LEFT JOIN vehicles v ON v.driver_id = d.driver_id
LEFT JOIN vehicle_types vt ON vt.type_id = v.type_id
WHERE d.verified = 'approved'
ORDER BY d.driver_id;

-- Make Shahid Afridi available
UPDATE drivers SET status = 'available' WHERE driver_id = 1;

-- Add a vehicle for New Driver Test (driver_id = 12)
-- Let's give him an Economy vehicle (type_id = 2)
INSERT INTO vehicles (driver_id, type_id, make, model, year, plate_no, color, status)
VALUES (12, 2, 'Suzuki', 'Mehran', 2022, 'NEW-123', 'Silver', 'active');

SELECT 
    d.driver_id,
    d.full_name,
    d.status as driver_status,
    vt.type_name
FROM drivers d
JOIN vehicles v ON v.driver_id = d.driver_id
JOIN vehicle_types vt ON vt.type_id = v.type_id
WHERE d.status = 'available' AND d.verified = 'approved';

SHOW CREATE PROCEDURE CustomerPayRide;

DROP PROCEDURE IF EXISTS CustomerPayRide;

DELIMITER $$

CREATE PROCEDURE CustomerPayRide(
    IN p_booking_id  INT,
    IN p_customer_id INT,
    IN p_method      VARCHAR(20)
)
BEGIN
    DECLARE v_fare DECIMAL(10,2);
    DECLARE v_driver_id INT;

    SELECT fare, driver_id INTO v_fare, v_driver_id
    FROM bookings 
    WHERE booking_id = p_booking_id;

    IF p_method = 'wallet' THEN
        CALL PayWithWallet(p_booking_id, p_customer_id);
    ELSE
        UPDATE payments 
        SET status = 'completed', method = p_method, paid_at = NOW()
        WHERE booking_id = p_booking_id;

        UPDATE bookings 
        SET status = 'completed', dropoff_time = NOW()
        WHERE booking_id = p_booking_id;
    END IF;

    -- ========== ADD THESE LINES ==========
    -- Update driver status to available
    UPDATE drivers 
    SET status = 'available' 
    WHERE driver_id = v_driver_id;
    
    -- Update driver earnings and trip count
    UPDATE drivers 
    SET total_trips = total_trips + 1,
        total_earnings = total_earnings + v_fare
    WHERE driver_id = v_driver_id;
    -- ========== END OF ADDITIONS ==========

    INSERT INTO system_logs (entity_type, entity_id, action, description)
    VALUES ('payment', p_booking_id, 'CUSTOMER_PAID',
            CONCAT('PKR ', v_fare, ' paid via ', p_method));
END$$

DELIMITER ;

SHOW CREATE PROCEDURE CustomerPayRide;

ALTER TABLE drivers MODIFY COLUMN cnic VARCHAR(15) NULL;

ALTER TABLE drivers DROP INDEX cnic;
ALTER TABLE drivers DROP INDEX cnic_UNIQUE;
ALTER TABLE drivers DROP INDEX cnic_2;

-- 3. Verify
DESCRIBE drivers;
USE ride_fleet_db;
SHOW TABLES;

SHOW triggers;

