
-- Real Estate Agency: Property Listings

CREATE TABLE IF NOT EXISTS properties (
    property_id TEXT PRIMARY KEY,
    address TEXT NOT NULL,
    price REAL NOT NULL,
    status TEXT NOT NULL
);

INSERT OR IGNORE INTO properties
(property_id, address, price, status)
VALUES
('P101', '123 Oak Street', 350000.00, 'available'),
('P102', '456 Pine Avenue', 425000.00, 'available'),
('P103', '789 Maple Drive', 295000.00, 'pending'),
('P104', '321 Palm Boulevard', 510000.00, 'available'),
('P105', '654 Lake Road', 375000.00, 'sold');



-- Showing appointments

CREATE TABLE IF NOT EXISTS showings (
    showing_id TEXT PRIMARY KEY,
    property_id TEXT NOT NULL,
    customer TEXT NOT NULL,
    showing_date TEXT NOT NULL,
    showing_time TEXT NOT NULL
);

INSERT OR IGNORE INTO showings
(showing_id, property_id, customer, showing_date, showing_time)
VALUES
('S101', 'P101', 'John Smith', '2026-12-01', '14:00'),
('S102', 'P102', 'Jane Miller', '2026-12-02', '11:00'),
('S103', 'P103', 'David Brown', '2026-12-03', '13:00'),
('S104', 'P104', 'Sarah Wilson', '2026-12-04', '10:00'),
('S105', 'P105', 'Michael Davis', '2026-12-05', '15:00');

-- Staff approval requests

CREATE TABLE IF NOT EXISTS change_requests (
    number INTEGER PRIMARY KEY AUTOINCREMENT,
    showing_id TEXT NOT NULL,
    new_time TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'waiting'
);
