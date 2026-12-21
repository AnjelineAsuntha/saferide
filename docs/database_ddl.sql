CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    phone_number VARCHAR(15) UNIQUE NOT NULL,
    secret_pin VARCHAR(4) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE emergency_contacts (
    contact_id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(user_id) ON DELETE CASCADE,
    contact_name VARCHAR(100),
    contact_phone VARCHAR(15) NOT NULL
);

CREATE TABLE crime_records (
    record_id SERIAL PRIMARY KEY,
    district_name VARCHAR(100) NOT NULL,
    year INT NOT NULL,
    hour INT CHECK (hour IS NULL OR (hour >= 0 AND hour <= 23)),
    incident_count INT DEFAULT 1
);

CREATE TABLE crowdsourced_reports (
    report_id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(user_id) ON DELETE SET NULL,
    latitude DECIMAL(9,6) NOT NULL,
    longitude DECIMAL(9,6) NOT NULL,
    category VARCHAR(50) NOT NULL,
    description TEXT,
    reported_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE trip_logs (
    trip_id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(user_id) ON DELETE CASCADE,
    origin_lat DECIMAL(9,6),
    origin_lng DECIMAL(9,6),
    dest_lat DECIMAL(9,6),
    dest_lng DECIMAL(9,6),
    risk_score VARCHAR(20),
    travel_time TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);