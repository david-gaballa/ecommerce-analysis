"""Run analytical queries and display results."""
import sqlite3
from pathlib import Path

DATABASE_PATH = Path("data/analytics_ecommerce.db")

def connect_database():
    if not DATABASE_PATH.exists():
        print(f"✗ Database not found. Run: python analytics_setup.py")
        return None
    return sqlite3.connect(str(DATABASE_PATH))

def format_table(rows):
    if not rows:
        return "No results"
    return "\n".join(str(row) for row in rows)

def run_queries():
    conn = connect_database()
    if not conn:
        return
    
    cursor = conn.cursor()
    
    print("\n" + "="*80)
    print("SAMPLE QUERY RESULTS - eCommerce Analytics")
    print("="*80 + "\n")
    
    # Query 1: Top Products by Revenue
    print("-" * 80)
    print("Query 1: Top Products by Revenue")
    print("-" * 80)
    cursor.execute("""
        SELECT p.product_name, COUNT(*) as sales, ROUND(SUM(oi.line_total), 2) as revenue
        FROM products p
        LEFT JOIN order_items oi ON p.product_id = oi.product_id
        GROUP BY p.product_id
        ORDER BY revenue DESC
        LIMIT 5
    """)
    for row in cursor.fetchall():
        print(f"  {row[0]:30} | Sales: {row[1]:4} | Revenue: ${row[2]:10,.2f}")
    
    # Query 2: Customer Segments
    print("\n" + "-" * 80)
    print("Query 2: Customer Segments by Purchases")
    print("-" * 80)
    cursor.execute("""
        SELECT 
            CASE 
                WHEN purchase_count = 1 THEN 'One-Time Buyer'
                WHEN purchase_count BETWEEN 2 AND 5 THEN 'Repeat Customer'
                ELSE 'Loyal Customer'
            END as segment,
            COUNT(*) as count
        FROM (
            SELECT customer_id, COUNT(order_id) as purchase_count
            FROM orders
            GROUP BY customer_id
        )
        GROUP BY segment
    """)
    for row in cursor.fetchall():
        print(f"  {row[0]:20} | Count: {row[1]}")
    
    # Query 3: Category Revenue
    print("\n" + "-" * 80)
    print("Query 3: Revenue by Category")
    print("-" * 80)
    cursor.execute("""
        SELECT c.category_name, ROUND(SUM(oi.line_total), 2) as revenue
        FROM categories c
        LEFT JOIN products p ON c.category_id = p.category_id
        LEFT JOIN order_items oi ON p.product_id = oi.product_id
        GROUP BY c.category_id
        ORDER BY revenue DESC
    """)
    for row in cursor.fetchall():
        if row[1]:
            print(f"  {row[0]:20} | Revenue: ${row[1]:10,.2f}")
    
    # Query 4: Monthly Orders
    print("\n" + "-" * 80)
    print("Query 4: Monthly Order Summary")
    print("-" * 80)
    cursor.execute("""
        SELECT DATE(order_date, 'start of month') as month, COUNT(*) as orders, ROUND(SUM(total_amount), 2) as revenue
        FROM orders
        GROUP BY DATE(order_date, 'start of month')
        ORDER BY month DESC
        LIMIT 6
    """)
    for row in cursor.fetchall():
        print(f"  {row[0]} | Orders: {row[1]:3} | Revenue: ${row[2]:10,.2f}")
    
    # Query 5: Top Customers
    print("\n" + "-" * 80)
    print("Query 5: Top Customers by Spending")
    print("-" * 80)
    cursor.execute("""
        SELECT c.first_name || ' ' || c.last_name as name, COUNT(o.order_id) as orders, ROUND(SUM(o.total_amount), 2) as spent
        FROM customers c
        LEFT JOIN orders o ON c.customer_id = o.customer_id
        GROUP BY c.customer_id
        ORDER BY spent DESC
        LIMIT 5
    """)
    for row in cursor.fetchall():
        if row[2]:
            print(f"  {row[0]:20} | Orders: {row[1]} | Spent: ${row[2]:10,.2f}")
    
    print("\n" + "="*80 + "\n")
    conn.close()

if __name__ == "__main__":
    run_queries()
