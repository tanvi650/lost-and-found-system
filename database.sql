CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username TEXT UNIQUE,
    password TEXT
);

CREATE TABLE items (
    id SERIAL PRIMARY KEY,
    name TEXT,
    description TEXT,
    status TEXT,
    location TEXT,
    approval_status VARCHAR(20) DEFAULT 'Pending',
    phone VARCHAR(15),
    username TEXT
);