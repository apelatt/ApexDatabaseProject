"""
APEX RETAIL - INTERACTIVE CLI MANAGEMENT SYSTEM
File: apex_cli.py
IB Computer Science HL - Topic A3: Database Systems
"""
import sqlite3

DB_FILE = "apex_retail.db"

def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def add_customer():
    first = input("Enter your first name").strip()
    last = input("Enter your last name").strip()
    email = input("Enter your email").strip()
    phone = input("Enter your phone number").strip()
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO customers (first_name, last_name, email, phone)
            VALUES (?, ?, ?, ?);
        """, (first, last, email, phone))
        conn.commit()
        print(f"\nSuccessfully registered {first} {last}.")
    except sqlite3.IntegrityError:
        print("\nError: A customer with that email already exists.")
    finally:
        conn.close()

def search_customer():
    query = input("Search customer by exact last name: ").strip()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.customer_id, c.first_name, c.last_name, c.email,
               o.order_id, o.order_date, o.payment_method
        FROM customers c
        LEFT JOIN orders o ON c.customer_id = o.customer_id   
        WHERE c.last_name = ?;
    """, (query,))
    results = cursor.fetchall()
    conn.close()
    if not results:
        print("No customer found.")
        return
    for c_id, first, last, email, o_id, o_date, pay in results:
        if o_id is not None:
            print(f"[{c_id}] {first} {last} ({email}) | Order #{o_id} on {o_date} ({pay})")
        else:
            print(f"[{c_id}] {first} {last} ({email}) | No orders placed yet")

def update_product_price():
    product_id = int(input("Enter product ID")) # int
    new_price = float(input("Enter new price"))# float
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE products SET price = ? WHERE product_id = ?;",
        (new_price, product_id)
    )
    conn.commit()
    if cursor.rowcount > 0:
        print(f"\nUpdated product #{product_id} to ${new_price:.2f}.")
    else:
        print("\nProduct ID not found.")
    conn.close()

def delete_order():
    order_id = int(input("Enter Order ID to DELETE: "))
    confirm = input(f"Are you sure you want to delete Order #{order_id} and all its line items? (y/n): ")
    if confirm.lower() == 'y':
        conn = get_connection()
        cursor = conn.cursor()
        try:
            # Child rows in order_items must be deleted before the parent order
            cursor.execute("DELETE FROM order_items WHERE order_id = ?;", (order_id,))
            cursor.execute("DELETE FROM orders WHERE order_id = ?;", (order_id,))
            conn.commit()
            if cursor.rowcount > 0:
                print(f"\nOrder #{order_id} and its line items deleted.")
            else:
                print("\nOrder ID not found.")
        except sqlite3.Error as e:
            conn.rollback()
            print(f"\nDelete failed: {e}")
        finally:
            conn.close()

def display_all_products():
    conn=get_connection()
    cursor=conn.cursor()
    try:
        cursor.execute("SELECT * FROM products")
        results=cursor.fetchall()
        for product_id, name, price in results:
            if product_id is not None:
                print(f"[{product_id}] {name} {price} | Product #{product_id}")
    except:
        print("No products found")
    finally:
        conn.close()

def sort_orders():
    # TODO: Ask the user how to sort (e.g., by order_date or total_amount)
    # and display the sorted orders using a JOIN with customers and order_items
    conn=get_connection()
    cursor=conn.cursor()
    valid_input = {
        "order_date":"orders.order_date",
        "total_amount":"total_amount",
        "customer_id":"orders.customer_id",
    }
    try:
        how_to_sort=input("How do you want to sort the data (order_date, total_amount, customer_id)").strip()
        print("hi")
        if how_to_sort in valid_input:
            query = f"""
            SELECT * FROM orders 
            INNER JOIN customers ON orders.customer_id = customers.customer_id
            LEFT JOIN order_items ON orders.order_id = order_items.order_id
            GROUP BY orders.order_id, orders.order_date, orders.payment_method, orders.customer_id, orders.warehouse_id
            ORDER BY {how_to_sort}
            """
            cursor.execute(query)
            results=cursor.fetchall()
            if results:
                for order_id, order_date, payment_method, customer_id, warehouse_id in results:
                    if how_to_sort == "order_date":
                        print(f"[{order_id}] {order_date} {payment_method} {warehouse_id} | Product #{customer_id}")
                    elif how_to_sort == "total_amount":
                        print(f"[{order_id}] {order_date} {payment_method} {warehouse_id} | Product #{customer_id}")
                    elif how_to_sort == "customer_id":
                        print(f"[{order_id}] {order_date} {payment_method} {warehouse_id} | Product #{customer_id}")
            else:
                print("No orders to sort")
        else:
            print("Invalid selection. Try again.")
    except:
        print("No orders to sort")
    finally:
        conn.close()

# -------------------------------------------------------------
# MAIN LOOP
# -------------------------------------------------------------
def main_menu():
    menu = """
========================================
   APEX RETAIL DATABASE MANAGEMENT
========================================
[1] Add New Customer (CREATE)
[2] Search Customer & Orders (READ)
[3] Update Product Price (UPDATE)
[4] Delete Order Record (DELETE)
[5] Display All Products
[6] Sort Orders
[7] Exit
Choose an option (1-7): """
    while True:
        choice = input(menu).strip()
        if choice == '1':
            add_customer()
        elif choice == '2':
            search_customer()
        elif choice == '3':
            update_product_price()
        elif choice == '4':
            delete_order()
        elif choice == '5':
            display_all_products()
        elif choice == '6':
            sort_orders()
        elif choice == '7':
            print("Exiting application. Goodbye!")
            break
        else:
            print("Invalid selection. Try again.")

if __name__ == "__main__":
    main_menu()