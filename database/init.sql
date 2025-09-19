-- Customer 360 POC Database Schema

CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    phone VARCHAR(15) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    tier VARCHAR(20) DEFAULT 'regular',
    balance DECIMAL(10,2) DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE locations (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    type VARCHAR(50) NOT NULL,
    latitude DECIMAL(10,8) NOT NULL,
    longitude DECIMAL(11,8) NOT NULL,
    radius_meters INTEGER DEFAULT 100,
    partner_offers JSONB
);

CREATE TABLE location_events (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    location_id INTEGER REFERENCES locations(id),
    latitude DECIMAL(10,8) NOT NULL,
    longitude DECIMAL(11,8) NOT NULL,
    event_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    event_type VARCHAR(20) DEFAULT 'entry'
);

CREATE TABLE offers (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    location_id INTEGER REFERENCES locations(id),
    offer_type VARCHAR(50) NOT NULL,
    coupon_code VARCHAR(20) UNIQUE,
    amount DECIMAL(10,2),
    min_spend DECIMAL(10,2),
    expires_at TIMESTAMP,
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Mock Data
INSERT INTO customers (phone, name, email, tier, balance) VALUES
('+919876543210', 'Rahul Sharma', 'rahul@email.com', 'premium', 500.00),
('+919876543211', 'Priya Singh', 'priya@email.com', 'regular', 200.00),
('+919876543212', 'Amit Kumar', 'amit@email.com', 'premium', 800.00);

INSERT INTO locations (name, type, latitude, longitude, radius_meters, partner_offers) VALUES
('Phoenix Mall Subway', 'restaurant', 28.5355, 77.3910, 50, '{"subway": {"min_recharge": 150, "coupon_value": 100, "min_spend": 300}}'),
('DLF Mall Starbucks', 'cafe', 28.4595, 77.0266, 75, '{"starbucks": {"min_recharge": 200, "coupon_value": 150, "min_spend": 400}}'),
('Select City Walk KFC', 'restaurant', 28.4983, 77.0919, 60, '{"kfc": {"min_recharge": 100, "coupon_value": 75, "min_spend": 250}}');