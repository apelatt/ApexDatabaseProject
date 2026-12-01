import sqlite3
conn = sqlite3.connect("apex_retail.db")
try:
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")
    # Ensure tables exist with exact Part 2 constraints (AUTOINCREMENT & UNIQUE)
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT
        );
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            price REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS warehouses (
            warehouse_id INTEGER PRIMARY KEY AUTOINCREMENT,
            warehouse_name TEXT UNIQUE NOT NULL,
            location TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_date TEXT NOT NULL,
            payment_method TEXT,
            customer_id INTEGER,
            warehouse_id INTEGER,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
            FOREIGN KEY (warehouse_id) REFERENCES warehouses(warehouse_id)
        );
        CREATE TABLE IF NOT EXISTS order_items (
            order_line INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            product_id INTEGER,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        );
    """)
    # 1. Insert test customers
    cursor.executemany("""
        INSERT OR IGNORE INTO customers (customer_id, first_name, last_name, email, phone)
        VALUES (?, ?, ?, ?, ?);
    """, [
        (1, 'Jane', 'Doe', 'jane@example.com', '555-0100'),
        (2, 'Marcus', 'Lindqvist', 'marcus@example.com', '555-0101')
    ])
    # 2. Insert test products (matches 3-column schema: product_id, name, price)
    cursor.executemany("""
        INSERT OR IGNORE INTO products (product_id, name, price)
        VALUES (?, ?, ?);
    """, [
        (1, 'Endurance GPS Watch', 299.99),
        (2, 'Carbon Road Bike Shoes', 250.00),
        (3, 'Hydration Pack 2L', 75.00)
    ])
    # 3. Insert test warehouses (matches warehouse_id, warehouse_name, location)
    cursor.executemany("""
        INSERT OR IGNORE INTO warehouses (warehouse_id, warehouse_name, location)
        VALUES (?, ?, ?);
    """, [
        (1, 'Central Hub', 'Chicago, IL'),
        (2, 'West Coast', 'Reno, NV')
    ])
    # 4. Insert test orders
    cursor.executemany("""
        INSERT OR IGNORE INTO orders (order_id, order_date, customer_id, warehouse_id, payment_method)
        VALUES (?, ?, ?, ?, ?);
    """, [
        (101, '2026-08-01', 1, 1, 'Credit Card'),
        (102, '2026-08-02', 2, 2, 'PayPal')
    ])
    # 5. Insert test order line items
    # Order 101: 1 GPS Watch (299.99) + 1 Bike Shoes (250.00) = $549.99 (Hits > $500 requirement)
    # Order 102: 2 Hydration Packs (75.00 x 2) = $150.00
    cursor.executemany("""
        INSERT OR IGNORE INTO order_items (order_line, order_id, product_id, quantity, unit_price)
        VALUES (?, ?, ?, ?, ?);
    """, [
        (1, 101, 1, 1, 299.99),
        (2, 101, 2, 1, 250.00),
        (3, 102, 3, 2, 75.00)
    ])
    conn.commit()
    print("Sample test data with line items inserted successfully!")
finally:
    conn.close()