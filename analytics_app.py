import sqlite3

DB_FILE = "apex_retail.db"

def run_analysis_query(title, sql_query):
    """Executes an SQL query and prints the output in a clean table."""
    print("\n" + "=" * 60)
    print(f"REPORT: {title.upper()}")
    print("=" * 60)
    try:
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute(sql_query)
            headers = [description[0] for description in cursor.description]
            rows = cursor.fetchall()
            if not rows:
                print("No data found matching this query criteria.")
                return
            col_widths = [max(len(str(val)) for val in col) for col in zip(*rows, headers)]
            header_str = " | ".join(f"{h:<{w}}" for h, w in zip(headers, col_widths))
            print(header_str)
            print("-" * len(header_str))
            for row in rows:
                print(" | ".join(f"{str(val):<{w}}" for val, w in zip(row, col_widths)))  
    except sqlite3.Error as e:
        print(f"SQL Execution Error: {e}")
def main():
    # Example Query: Verifies your connection works
    customer_list_query = """
    SELECT customer_id, first_name, last_name, email 
    FROM customers 
    ORDER BY last_name ASC;
    """
    run_analysis_query("Global Customer Directory", customer_list_query)
    high_value_query = """
    SELECT order_id, product_id, unit_price
    FROM order_items
    WHERE unit_price>100
    ORDER BY unit_price DESC;
    """
    run_analysis_query("High-Value Line Items", high_value_query)
    two_table_join = """
    SELECT order_id, first_name, last_name, order_date
    FROM customers INNER JOIN orders ON customers.customer_id = orders.customer_id;
    """
    run_analysis_query("Customer Orders", two_table_join)
    master_invoice_query = """
    SELECT orders.order_id, first_name, last_name, order_date, 
    SUM(order_items.quantity * order_items.unit_price) AS total_amount
    FROM customers INNER JOIN orders ON customers.customer_id = orders.customer_id 
    INNER JOIN order_items ON orders.order_id = order_items.order_id
    GROUP BY orders.order_id
    HAVING total_amount > 500;
    """
    run_analysis_query("Invoice Query", master_invoice_query)
    warehouse_distribution_query = """
    SELECT warehouse_name, COUNT(orders.order_id) AS total_orders
    FROM warehouses INNER JOIN orders ON warehouses.warehouse_id = orders.warehouse_id
    GROUP BY warehouses.warehouse_id;
    """
    run_analysis_query("Warehouse Distribution Query", warehouse_distribution_query)
    # --- YOUR ANALYSIS TASKS GO ABOVE ---

if __name__ == "__main__":
    main()