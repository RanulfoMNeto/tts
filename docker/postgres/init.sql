-- Sample e-commerce schema for demos and tests

CREATE TABLE categories (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL UNIQUE,
    description TEXT
);

CREATE TABLE products (
    id          SERIAL PRIMARY KEY,
    category_id INTEGER NOT NULL REFERENCES categories (id),
    name        VARCHAR(200) NOT NULL,
    price_cents INTEGER NOT NULL CHECK (price_cents >= 0),
    stock INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    email      VARCHAR(255) NOT NULL UNIQUE,
    full_name  VARCHAR(200) NOT NULL,
    country    VARCHAR(80)
);

CREATE TABLE orders (
    id           SERIAL PRIMARY KEY,
    customer_id  INTEGER NOT NULL REFERENCES customers (id),
    status       VARCHAR(40) NOT NULL DEFAULT 'pending',
    ordered_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    total_cents  INTEGER NOT NULL DEFAULT 0 CHECK (total_cents >= 0)
);

CREATE TABLE order_items (
    id         SERIAL PRIMARY KEY,
    order_id   INTEGER NOT NULL REFERENCES orders (id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products (id),
    quantity   INTEGER NOT NULL CHECK (quantity > 0),
    unit_cents INTEGER NOT NULL CHECK (unit_cents >= 0)
);

CREATE INDEX idx_products_category ON products (category_id);
CREATE INDEX idx_orders_customer ON orders (customer_id);
CREATE INDEX idx_order_items_order ON order_items (order_id);

INSERT INTO categories (name, description) VALUES
    ('Electronics', 'Gadgets and devices'),
    ('Books', 'Physical and reference books');

INSERT INTO products (category_id, name, price_cents, stock) VALUES
    (1, 'Wireless Mouse', 2999, 120),
    (1, 'USB-C Cable', 1299, 300),
    (2, 'SQL Pocket Guide', 2499, 45);

INSERT INTO customers (email, full_name, country) VALUES
    ('ana@example.com', 'Ana Silva', 'PT'),
    ('bruno@example.com', 'Bruno Costa', 'BR');

INSERT INTO orders (customer_id, status, total_cents) VALUES
    (1, 'paid', 4298),
    (2, 'pending', 1299);

INSERT INTO order_items (order_id, product_id, quantity, unit_cents) VALUES
    (1, 1, 1, 2999),
    (1, 2, 1, 1299),
    (2, 2, 1, 1299);
