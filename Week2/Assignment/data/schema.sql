CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY,
    employee VARCHAR(100),
    category VARCHAR(50) NOT NULL,
    amount NUMERIC(12, 2) NOT NULL CHECK (amount > 0),
    status VARCHAR(30) NOT NULL DEFAULT 'PENDING',
    approval VARCHAR(30) NOT NULL
);