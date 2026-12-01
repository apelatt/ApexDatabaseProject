import sqlite3
# This tells Python to create a database file named apex_retail.db right in this folder
DB_FILE = "apex_retail.db"

def main():
    try:
        # Establish a connection to the built-in SQLite engine
        # (This instantly creates the file if it doesn't exist yet!)
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        print("Successfully connected to the database engine.")
        # Turn on foreign key constraints so SQLite enforces referential integrity
        cursor.execute("PRAGMA foreign_keys = ON;")
        # --- YOUR ENGINEERING TASK IS BELOW ---
        # A list of strings holding your DDL SQL commands to create your 5 tables
        sql_tables = [
            # Table 1: Customers
            """
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                phone TEXT
            );
            """,
            # Table 2: Products
            """
            CREATE TABLE IF NOT EXISTS products (
                product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name UNIQUE NOT NULL,
                price REAL NOT NULL
            );
            """,
            # Table 3: Warehouses
            """
            CREATE TABLE IF NOT EXISTS warehouses (
                warehouse_id INTEGER PRIMARY KEY AUTOINCREMENT,
                warehouse_name UNIQUE NOT NULL,
                location TEXT NOT NULL
            )
            """,
            # Table 4: Orders
            """
            CREATE TABLE IF NOT EXISTS orders (
                order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_date DATE NOT NULL,
                payment_method TEXT NOT NULL,
                customer_id INTEGER,
                warehouse_id INTEGER,
                FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
                FOREIGN KEY (warehouse_id) REFERENCES warehouses(warehouse_id)
            )
            """,
            # Table 5: Order_Items
            """
            CREATE TABLE IF NOT EXISTS order_items (
                order_line INTEGER PRIMARY KEY AUTOINCREMENT,
                quantity INTEGER,
                unit_price INTEGER NOT NULL,
                order_id INTEGER,
                product_id INTEGER,
                FOREIGN KEY (order_id) REFERENCES orders(order_id),
                FOREIGN KEY (product_id) REFERENCES products(product_id)
            )
            """
        ]
        # --- YOUR ENGINEERING TASK IS ABOVE ---
        # Loop through your list and run your SQL DDL scripts one by one
        for sql in sql_tables:
            if sql.strip():  # Skip empty placeholder slots
                cursor.execute(sql)
        # Commit the changes to save them to the file permanently
        conn.commit()
        print("Database tables successfully created and verified!")
    except sqlite3.Error as e:
        print(f"Database Build Error: {e}")
    finally:
        # Always close the connection when finished
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    main()