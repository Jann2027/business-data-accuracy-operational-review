PRAGMA foreign_keys = OFF;

CREATE TABLE customers (
    customer_id TEXT,
    segment TEXT,
    region TEXT,
    signup_date TEXT,
    status TEXT
);

CREATE TABLE invoices (
    record_id TEXT PRIMARY KEY,
    invoice_id TEXT,
    customer_id TEXT,
    invoice_date TEXT,
    due_date TEXT,
    amount REAL,
    currency TEXT,
    status TEXT,
    product_category TEXT
);

CREATE TABLE payments (
    payment_id TEXT PRIMARY KEY,
    invoice_record_id TEXT,
    payment_date TEXT,
    amount REAL
);

CREATE TABLE ai_labels (
    record_id TEXT PRIMARY KEY,
    predicted_label TEXT,
    confidence REAL,
    explanation TEXT
);

CREATE TABLE reference_labels (
    record_id TEXT PRIMARY KEY,
    expected_label TEXT
);

CREATE INDEX idx_invoices_customer ON invoices(customer_id);
CREATE INDEX idx_invoices_invoice_id ON invoices(invoice_id);
CREATE INDEX idx_payments_invoice_record ON payments(invoice_record_id);

