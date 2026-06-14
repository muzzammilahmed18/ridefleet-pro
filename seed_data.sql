-- ============================================================
-- RIDE BOOKING & FLEET MANAGEMENT SYSTEM
-- seed_data.sql — Sample Data (100+ rows)
-- ============================================================

USE ride_fleet_db;

-- ADMIN: admin@ridefleet.com / admin123
INSERT INTO users (full_name, email, password_hash, role) VALUES
('Super Admin', 'admin@ridefleet.com',
 'scrypt:32768:8:1$0pkCjZoDLqTjELoh$0cd84a2ea4254ba268c29d5c90ca22513919c10a7aa8783b888a2b2fe762c5b2059b0f17abc01e3a1f07fe02a3ea61061d4b27a868f6ac9c4270b75685f59078',
 'admin');

-- DRIVER: shahid.dr@gmail.com / driver123
INSERT INTO users (full_name, email, password_hash, role, linked_id) VALUES
('Shahid Afridi', 'shahid.dr@gmail.com',
 'scrypt:32768:8:1$QN16XkyTrJzyu0Bb$d1f9b0ddec0cce970e83cf70d75e8c49b168dda6078173bc10bc9a6fd249e10f5e323df4f928a21f4acc58b26c814d1b4f729229ddf774d01af73255d1683dcf',
 'driver', 1);

-- CUSTOMER: ahmed.khan@gmail.com / customer123
INSERT INTO users (full_name, email, password_hash, role, linked_id) VALUES
('Ahmed Khan', 'ahmed.khan@gmail.com',
 'scrypt:32768:8:1$ASPCkHoQKcRFJKFi$e55942b2c8f63096fa0329134e980703fe8ad7aedab1a7414723f5de3881a442f08e757303a95733275df2a5b7f79c17b1598bbc622408ca38d965d58a392489',
 'customer', 1);

-- ─────────────────────────────────────────
-- LOCATIONS
-- ─────────────────────────────────────────
INSERT INTO locations (city, area, latitude, longitude) VALUES
('Islamabad', 'F-7 Markaz', 33.7215, 73.0578),
('Islamabad', 'G-9 Markaz', 33.6844, 73.0479),
('Islamabad', 'Blue Area', 33.7200, 73.0600),
('Islamabad', 'I-8 Sector', 33.6700, 73.0900),
('Islamabad', 'DHA Phase 2', 33.5400, 73.1200),
('Rawalpindi', 'Saddar', 33.5990, 73.0479),
('Rawalpindi', 'Bahria Town', 33.5300, 73.1000),
('Rawalpindi', 'Chaklala Scheme', 33.6100, 73.0800),
('Rawalpindi', 'Westridge', 33.5800, 73.0600),
('Haripur', 'City Center', 33.9980, 72.9147),
('Haripur', 'GT Road', 33.9950, 72.9100),
('Abbottabad', 'Jinnahabad', 34.1463, 73.2117),
('Abbottabad', 'Cant Area', 34.1500, 73.2200),
('Peshawar', 'University Road', 34.0100, 71.5900),
('Lahore', 'Gulberg III', 31.5200, 74.3400);

-- ─────────────────────────────────────────
-- VEHICLE TYPES
-- ─────────────────────────────────────────
INSERT INTO vehicle_types (type_name, base_fare, per_km_rate, capacity, description) VALUES
('Bike',     30.00,  8.00, 1, 'Fast, affordable single-rider motorbike'),
('Economy',  80.00, 15.00, 4, 'Standard budget car, air-conditioned'),
('Business', 150.00, 25.00, 4, 'Premium sedan with extra comfort'),
('Mini Van', 200.00, 30.00, 7, 'Spacious van for groups or families'),
('Rickshaw', 40.00,  10.00, 2, 'Auto rickshaw for short trips');

-- ─────────────────────────────────────────
-- CUSTOMERS
-- ─────────────────────────────────────────
INSERT INTO customers (full_name, email, phone, cnic, address, rating, total_rides, wallet_balance) VALUES
('Ahmed Khan',       'ahmed.khan@gmail.com',     '0300-1234567', '37405-1234567-1', 'F-7/1, Islamabad', 4.80, 22, 500.00),
('Sara Malik',       'sara.malik@yahoo.com',     '0301-2345678', '37405-2345678-2', 'G-9, Islamabad',   4.90, 35, 1200.00),
('Bilal Hussain',    'bilal.h@hotmail.com',      '0302-3456789', '37405-3456789-3', 'Saddar, Rwp',      4.70, 10, 200.00),
('Fatima Noor',      'fatima.n@gmail.com',       '0303-4567890', '37405-4567890-4', 'Bahria, Rwp',      4.95, 58, 3000.00),
('Usman Ali',        'usman.ali@gmail.com',      '0304-5678901', '37405-5678901-5', 'Haripur City',     4.60, 7,  100.00),
('Zainab Shahid',    'zainab.s@gmail.com',       '0305-6789012', '37405-6789012-6', 'I-8, Islamabad',   4.85, 19, 800.00),
('Hamza Iqbal',      'hamza.iq@gmail.com',       '0306-7890123', '37405-7890123-7', 'DHA, Islamabad',   4.75, 30, 600.00),
('Ayesha Butt',      'ayesha.b@yahoo.com',       '0307-8901234', '37405-8901234-8', 'Blue Area, Isb',   4.88, 44, 2200.00),
('Tariq Mehmood',    'tariq.m@gmail.com',        '0308-9012345', '37405-9012345-9', 'Abbottabad Cant',  4.55, 5,  50.00),
('Mehwish Raza',     'mehwish.r@gmail.com',      '0309-0123456', '37405-0123456-1', 'Jinnahabad, Abb',  4.92, 63, 4000.00),
('Imran Shah',       'imran.sh@gmail.com',       '0310-1234568', '13302-1234568-2', 'Gulberg, Lahore',  4.65, 12, 300.00),
('Nadia Farooq',     'nadia.f@gmail.com',        '0311-2345679', '13302-2345679-3', 'University Rd',    4.78, 27, 950.00);

-- ─────────────────────────────────────────
-- DRIVERS
-- ─────────────────────────────────────────
INSERT INTO drivers (full_name, email, phone, cnic, license_no, rating, total_trips, total_earnings, status, current_location_id) VALUES
('Shahid Afridi',    'shahid.dr@gmail.com',  '0320-1111111', '37405-1111111-1', 'LHR-2021-001', 4.90, 340, 85000.00, 'available', 1),
('Rizwan Ahmed',     'rizwan.dr@gmail.com',  '0321-2222222', '37405-2222222-2', 'ISB-2020-002', 4.75, 210, 52000.00, 'available', 2),
('Kamran Akbar',     'kamran.dr@gmail.com',  '0322-3333333', '37405-3333333-3', 'RWP-2019-003', 4.82, 290, 72000.00, 'offline',   6),
('Tariq Bashir',     'tariq.dr@gmail.com',   '0323-4444444', '37405-4444444-4', 'ISB-2022-004', 4.68, 155, 38000.00, 'available', 3),
('Asif Nawaz',       'asif.dr@gmail.com',    '0324-5555555', '37405-5555555-5', 'RWP-2021-005', 4.91, 420, 105000.00,'available', 7),
('Naveed Akhtar',    'naveed.dr@gmail.com',  '0325-6666666', '37405-6666666-6', 'HAR-2023-006', 4.55, 80,  20000.00, 'offline',   10),
('Zahid Ullah',      'zahid.dr@gmail.com',   '0326-7777777', '37405-7777777-7', 'ABB-2020-007', 4.80, 195, 48000.00, 'available', 12),
('Pervaiz Khan',     'pervaiz.dr@gmail.com', '0327-8888888', '37405-8888888-8', 'PES-2018-008', 4.72, 260, 65000.00, 'available', 14);

-- ─────────────────────────────────────────
-- VEHICLES
-- ─────────────────────────────────────────
INSERT INTO vehicles (driver_id, type_id, make, model, year, plate_no, color, status, last_service) VALUES
(1, 2, 'Toyota',  'Corolla',   2020, 'ISB-2020-AA-1234', 'White',  'active',      '2024-10-01'),
(2, 1, 'Honda',   'CD-70',     2022, 'ISB-2022-BB-5678', 'Black',  'active',      '2024-11-15'),
(3, 3, 'Honda',   'Civic',     2021, 'RWP-2021-CC-9012', 'Silver', 'maintenance', '2024-09-20'),
(4, 5, 'Bajaj',   'Rickshaw',  2023, 'ISB-2023-DD-3456', 'Yellow', 'active',      '2024-12-01'),
(5, 4, 'Toyota',  'Hiace',     2019, 'RWP-2019-EE-7890', 'White',  'active',      '2024-08-10'),
(6, 1, 'Yamaha',  'YBR-125',   2023, 'HAR-2023-FF-2345', 'Red',    'active',      '2025-01-10'),
(7, 2, 'Suzuki',  'Cultus',    2022, 'ABB-2022-GG-6789', 'Blue',   'active',      '2024-12-20'),
(8, 3, 'Honda',   'City',      2020, 'PES-2020-HH-0123', 'Grey',   'active',      '2024-11-05');

-- ─────────────────────────────────────────
-- ROUTES
-- ─────────────────────────────────────────
INSERT INTO routes (pickup_location_id, dropoff_location_id, distance_km, estimated_time) VALUES
(1,  2,  8.5,  20),   -- F-7 → G-9
(1,  3,  3.0,  10),   -- F-7 → Blue Area
(2,  6,  18.0, 35),   -- G-9 → Saddar Rwp
(3,  7,  22.0, 45),   -- Blue Area → Bahria Town
(6,  10, 55.0, 70),   -- Saddar → Haripur
(10, 12, 40.0, 55),   -- Haripur → Abbottabad
(12, 14, 90.0, 110),  -- Abbottabad → Peshawar
(1,  12, 130.0, 150), -- Islamabad → Abbottabad
(4,  5,  25.0, 40),   -- I-8 → DHA
(7,  8,  10.0, 25),   -- Bahria → Chaklala
(11, 10, 5.0,  15),   -- GT Road → Haripur City
(3,  6,  15.0, 30),   -- Blue Area → Saddar
(1,  15, 375.0, 300), -- Islamabad → Lahore
(2,  4,  12.0, 25),   -- G-9 → I-8
(5,  13, 135.0, 160); -- DHA → Abbottabad Cant

-- ─────────────────────────────────────────
-- BOOKINGS (30 records)
-- ─────────────────────────────────────────
INSERT INTO bookings (customer_id, driver_id, vehicle_id, route_id, type_id, booking_time, pickup_time, dropoff_time, fare, status) VALUES
(1,  1, 1, 1,  2, '2025-01-05 08:00:00', '2025-01-05 08:10:00', '2025-01-05 08:35:00', 207.50, 'completed'),
(2,  2, 2, 2,  1, '2025-01-05 09:00:00', '2025-01-05 09:05:00', '2025-01-05 09:20:00', 54.00,  'completed'),
(3,  4, 4, 12, 5, '2025-01-06 10:00:00', '2025-01-06 10:05:00', '2025-01-06 10:40:00', 190.00, 'completed'),
(4,  5, 5, 4,  4, '2025-01-06 14:00:00', '2025-01-06 14:05:00', '2025-01-06 15:00:00', 860.00, 'completed'),
(5,  6, 6, 11, 1, '2025-01-07 07:30:00', '2025-01-07 07:32:00', '2025-01-07 07:50:00', 90.00,  'completed'),
(6,  7, 7, 6,  2, '2025-01-07 11:00:00', '2025-01-07 11:10:00', '2025-01-07 12:10:00', 680.00, 'completed'),
(7,  8, 8, 7,  3, '2025-01-08 06:00:00', '2025-01-08 06:10:00', '2025-01-08 08:05:00', 2400.00,'completed'),
(8,  1, 1, 1,  2, '2025-01-08 09:00:00', '2025-01-08 09:08:00', '2025-01-08 09:35:00', 207.50, 'completed'),
(9,  2, 2, 2,  1, '2025-01-09 08:30:00', '2025-01-09 08:35:00', '2025-01-09 08:50:00', 54.00,  'completed'),
(10, 5, 5, 3,  4, '2025-01-09 13:00:00', '2025-01-09 13:05:00', '2025-01-09 13:45:00', 740.00, 'completed'),
(11, 7, 7, 6,  2, '2025-01-10 10:00:00', '2025-01-10 10:08:00', '2025-01-10 11:05:00', 680.00, 'completed'),
(12, 8, 8, 9,  3, '2025-01-10 15:00:00', '2025-01-10 15:05:00', '2025-01-10 15:45:00', 775.00, 'completed'),
(1,  1, 1, 3,  2, '2025-01-11 08:00:00', '2025-01-11 08:12:00', '2025-01-11 08:50:00', 350.00, 'completed'),
(2,  4, 4, 10, 5, '2025-01-11 09:30:00', '2025-01-11 09:33:00', '2025-01-11 10:00:00', 140.00, 'completed'),
(3,  5, 5, 4,  4, '2025-01-12 14:00:00', '2025-01-12 14:10:00', '2025-01-12 15:05:00', 860.00, 'completed'),
(4,  NULL, NULL, 1, 2, '2025-01-13 10:00:00', NULL, NULL, 207.50, 'cancelled'),
(5,  1, 1, 2,  2, '2025-01-14 08:00:00', '2025-01-14 08:10:00', '2025-01-14 08:25:00', 125.00, 'completed'),
(6,  7, 7, 5,  2, '2025-01-14 12:00:00', '2025-01-14 12:05:00', '2025-01-14 13:20:00', 905.00, 'completed'),
(7,  8, 8, 7,  3, '2025-01-15 05:30:00', '2025-01-15 05:40:00', '2025-01-15 07:35:00', 2400.00,'completed'),
(8,  2, 2, 11, 1, '2025-01-15 07:00:00', '2025-01-15 07:05:00', '2025-01-15 07:25:00', 90.00,  'completed'),
(9,  NULL, NULL, 3, 2, '2025-01-16 09:00:00', NULL, NULL, 350.00, 'pending'),
(10, 1, 1, 14, 2, '2025-01-16 11:00:00', '2025-01-16 11:08:00', '2025-01-16 11:38:00', 260.00, 'completed'),
(11, 5, 5, 4,  4, '2025-01-17 13:00:00', '2025-01-17 13:10:00', '2025-01-17 14:10:00', 860.00, 'completed'),
(12, 7, 7, 6,  2, '2025-01-17 16:00:00', '2025-01-17 16:10:00', '2025-01-17 17:10:00', 680.00, 'completed'),
(1,  4, 4, 12, 5, '2025-01-18 08:30:00', '2025-01-18 08:33:00', '2025-01-18 09:10:00', 190.00, 'completed'),
(2,  8, 8, 9,  3, '2025-01-18 10:00:00', '2025-01-18 10:05:00', '2025-01-18 10:50:00', 775.00, 'completed'),
(3,  NULL, NULL, 5, 2, '2025-01-19 07:00:00', NULL, NULL, 905.00, 'confirmed'),
(4,  1, 1, 1,  2, '2025-01-19 09:00:00', '2025-01-19 09:08:00', '2025-01-19 09:35:00', 207.50, 'completed'),
(5,  2, 2, 2,  1, '2025-01-20 08:00:00', '2025-01-20 08:05:00', '2025-01-20 08:22:00', 54.00,  'completed'),
(6,  NULL, NULL, 13, 2, '2025-01-20 06:00:00', NULL, NULL, 5700.00, 'pending');

-- ─────────────────────────────────────────
-- PAYMENTS
-- ─────────────────────────────────────────
INSERT INTO payments (booking_id, amount, method, status, transaction_ref, paid_at) VALUES
(1,  207.50, 'cash',      'completed', NULL,            '2025-01-05 08:35:00'),
(2,  54.00,  'wallet',    'completed', 'WLT-00001',     '2025-01-05 09:20:00'),
(3,  190.00, 'jazzcash',  'completed', 'JZC-00001',     '2025-01-06 10:40:00'),
(4,  860.00, 'cash',      'completed', NULL,            '2025-01-06 15:00:00'),
(5,  90.00,  'easypaisa', 'completed', 'ESP-00001',     '2025-01-07 07:50:00'),
(6,  680.00, 'card',      'completed', 'CRD-00001',     '2025-01-07 12:10:00'),
(7,  2400.00,'cash',      'completed', NULL,            '2025-01-08 08:05:00'),
(8,  207.50, 'wallet',    'completed', 'WLT-00002',     '2025-01-08 09:35:00'),
(9,  54.00,  'cash',      'completed', NULL,            '2025-01-09 08:50:00'),
(10, 740.00, 'jazzcash',  'completed', 'JZC-00002',     '2025-01-09 13:45:00'),
(11, 680.00, 'cash',      'completed', NULL,            '2025-01-10 11:05:00'),
(12, 775.00, 'card',      'completed', 'CRD-00002',     '2025-01-10 15:45:00'),
(13, 350.00, 'cash',      'completed', NULL,            '2025-01-11 08:50:00'),
(14, 140.00, 'easypaisa', 'completed', 'ESP-00002',     '2025-01-11 10:00:00'),
(15, 860.00, 'wallet',    'completed', 'WLT-00003',     '2025-01-12 15:05:00'),
(16, 207.50, 'cash',      'refunded',  NULL,            NULL),
(17, 125.00, 'cash',      'completed', NULL,            '2025-01-14 08:25:00'),
(18, 905.00, 'card',      'completed', 'CRD-00003',     '2025-01-14 13:20:00'),
(19, 2400.00,'cash',      'completed', NULL,            '2025-01-15 07:35:00'),
(20, 90.00,  'jazzcash',  'completed', 'JZC-00003',     '2025-01-15 07:25:00'),
(21, 350.00, 'cash',      'pending',   NULL,            NULL),
(22, 260.00, 'wallet',    'completed', 'WLT-00004',     '2025-01-16 11:38:00'),
(23, 860.00, 'cash',      'completed', NULL,            '2025-01-17 14:10:00'),
(24, 680.00, 'easypaisa', 'completed', 'ESP-00003',     '2025-01-17 17:10:00'),
(25, 190.00, 'cash',      'completed', NULL,            '2025-01-18 09:10:00'),
(26, 775.00, 'card',      'completed', 'CRD-00004',     '2025-01-18 10:50:00'),
(27, 905.00, 'cash',      'pending',   NULL,            NULL),
(28, 207.50, 'jazzcash',  'completed', 'JZC-00004',     '2025-01-19 09:35:00'),
(29, 54.00,  'cash',      'completed', NULL,            '2025-01-20 08:22:00'),
(30, 5700.00,'card',      'pending',   NULL,            NULL);