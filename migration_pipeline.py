import pandas as pd
import sqlite3

EXCEL_FILE = "Apex_Retail_Elite_Data_v2.xlsx"
DB_FILE = "apex_retail.db"

def parse_line_item(item_str):
    """
    Helper function: splits a raw item string such as
    'Swix Pro Top Speed Powder 40g (Expensive) (Qty: 1, Price: $180)'
    into ('Swix Pro Top Speed Powder 40g (Expensive)', 1, 180.0).
    """
    name_part, meta_part = item_str.strip().rsplit(" (Qty: ", 1)
    qty_str, price_str = meta_part.rstrip(")").split(", Price: $")
    return name_part.strip(), int(qty_str), float(price_str)

def migrate_data():
    print("Starting the Apex Retail ETL Data Pipeline...")
    try:
        raw_df = pd.read_excel(EXCEL_FILE, sheet_name="Raw Order Data")
        print(f"Successfully extracted {len(raw_df)} rows from Excel.")
    except Exception as e:
        print(f"Extraction Failed! Check your file path or sheet name: {e}")
        return
    # Connect to your existing SQLite database file
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")
    try:
        # 0. Clean Slate: Clear any test data from seed_data.py or previous runs
        # Child tables must be deleted first so foreign key constraints aren't violated!
        print("Clearing old test data...")
        cursor.execute("DELETE FROM order_items;")
        cursor.execute("DELETE FROM orders;")
        cursor.execute("DELETE FROM products;")
        cursor.execute("DELETE FROM customers;")
        cursor.execute("DELETE FROM warehouses;")
        cursor.execute("DELETE FROM sqlite_sequence;")  # Resets AUTOINCREMENT counters back to 1
        # 1. Warehouses (Parent Table)
        print("Processing Warehouses...")
        warehouses = raw_df[['ShipWarehouse', 'WarehouseLocation']].dropna().drop_duplicates()
        for _, row in warehouses.iterrows():
            cursor.execute("""
                INSERT OR IGNORE INTO warehouses (warehouse_name, location)
                VALUES (?, ?);
            """, (row['ShipWarehouse'], row['WarehouseLocation']))
        # --- YOUR MIGRATION TASKS ARE BELOW ---
        # 2. Customers (Parent Table)
        # Use columns: 'CustomerName', 'CustomerEmail', 'CustomerPhone'
        # Hint: Split CustomerName into first_name and last_name using .split(' ', 1)
        print("Processing Customers...")
        customers = raw_df[['CustomerName','CustomerEmail', 'CustomerPhone']].dropna().drop_duplicates()
        for _, row in customers.iterrows():
            first_name, last_name = row['CustomerName'].split(' ',1)
            cursor.execute("""
                INSERT OR IGNORE INTO customers (first_name, last_name, email, phone)
                VALUES (?, ?, ?, ?);
            """, (first_name, last_name, row['CustomerEmail'], row['CustomerPhone']))
        # 3. Products (Parent Table)
        # Hint: Loop over raw_df['ItemsOrdered'], split on '; ', call parse_line_item(item),
        # and INSERT OR IGNORE INTO products (name, price)
        print("Processing Products...")
        products = raw_df[['ItemsOrdered']].dropna().drop_duplicates()
        for _, row in products.iterrows():
            items = row['ItemsOrdered'].split(';')
            for item in items:
                name, quantity, price = parse_line_item(item)
                cursor.execute("""
                    INSERT OR IGNORE INTO products (name, price)
                    VALUES (?, ?);
                """, (name, price))
        # 4 & 5. Orders and Order_Items (Child Tables)
        # Hint: For each row in raw_df:
        #   a) Look up customer_id from customers WHERE email = ?
        #   b) Look up warehouse_id from warehouses WHERE warehouse_name = ?
        #   c) INSERT OR IGNORE INTO orders (order_id, order_date, customer_id, warehouse_id, payment_method)
        #   d) Split row['ItemsOrdered'] on '; ', parse each item, look up product_id from products WHERE name = ?,
        #      and INSERT INTO order_items (order_id, product_id, quantity, unit_price)
        print("Processing Orders and Line Items...")
        for _, row in raw_df.iterrows():
            cursor.execute("""
                SELECT customer_id FROM customers WHERE email = ?;""",
                (row['CustomerEmail'],))
            customer_id = cursor.fetchone()[0]
            cursor.execute("""
                SELECT warehouse_id FROM warehouses WHERE warehouse_name = ?;""",
                (row['ShipWarehouse'],))
            warehouse_id = cursor.fetchone()[0]
        Orders = raw_df[['ItemsOrdered']].dropna().drop_duplicates()
        items = row['ItemsOrdered'].split(';')
        for item in items:
            order_id, quantity, price = parse_line_item(item)
            print(item)
            cursor.execute("""
                INSERT OR IGNORE INTO orders (order_id, order_date, customer_id, warehouse_id, payment_method)
                VALUES (?, ?, ?, ?, ?);
            """, (row['OrderID'], row['OrderDate'], customer_id, warehouse_id, row['PaymentMethod']))
        # --- YOUR MIGRATION TASKS ARE ABOVE ---
        # Commit all changes to the database file safely (ACID Atomicity & Durability)
        conn.commit()
        print("ETL Pipeline executed successfully! Your database is now populated.")
    except sqlite3.Error as e:
        print(f"Database Insertion Error: {e}")
        conn.rollback()
        print("Transaction rolled back to preserve database integrity.")   
    finally:
        conn.close()
if __name__ == "__main__":
    migrate_data()