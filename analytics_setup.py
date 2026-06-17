"""
eCommerce Analytics Database - Setup
Creates database, schema, and loads sample data
"""
import sqlite3
import random
from datetime import datetime, timedelta
from pathlib import Path

DATABASE_PATH = Path("data/analytics_ecommerce.db")

def create_database():
    """Create database and schema."""
    DATABASE_PATH.parent.mkdir(exist_ok=True)
    
    # Delete if exists to start fresh
    if DATABASE_PATH.exists():
        DATABASE_PATH.unlink()
    
    conn = sqlite3.connect(str(DATABASE_PATH))
    cursor = conn.cursor()
    
    # Create categories table
    cursor.execute("""
        CREATE TABLE categories (
            category_id INTEGER PRIMARY KEY,
            category_name TEXT NOT NULL UNIQUE,
            description TEXT
        )
    """)
    
    # Create products table
    cursor.execute("""
        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY,
            category_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            sku TEXT NOT NULL UNIQUE,
            price DECIMAL(10, 2) NOT NULL,
            cost DECIMAL(10, 2) NOT NULL,
            stock_quantity INTEGER DEFAULT 0,
            FOREIGN KEY (category_id) REFERENCES categories(category_id),
            CHECK(price > 0),
            CHECK(cost >= 0)
        )
    """)
    
    # Create customers table
    cursor.execute("""
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            email TEXT NOT NULL UNIQUE,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            phone TEXT,
            country TEXT DEFAULT 'USA',
            state TEXT,
            city TEXT,
            postal_code TEXT,
            signup_date DATE NOT NULL,
            last_purchase_date DATE,
            lifetime_value DECIMAL(12, 2) DEFAULT 0,
            total_orders INTEGER DEFAULT 0,
            status TEXT DEFAULT 'active'
        )
    """)
    
    # Create orders table
    cursor.execute("""
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            order_date DATE NOT NULL,
            total_items INTEGER NOT NULL,
            subtotal DECIMAL(10, 2) NOT NULL,
            tax DECIMAL(10, 2) DEFAULT 0,
            shipping DECIMAL(10, 2) DEFAULT 0,
            discount DECIMAL(10, 2) DEFAULT 0,
            total_amount DECIMAL(10, 2) NOT NULL,
            order_status TEXT DEFAULT 'completed',
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
            CHECK(total_items > 0),
            CHECK(subtotal > 0)
        )
    """)
    
    # Create order_items table
    cursor.execute("""
        CREATE TABLE order_items (
            order_item_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price DECIMAL(10, 2) NOT NULL,
            line_total DECIMAL(10, 2) NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id),
            CHECK(quantity > 0)
        )
    """)
    
    conn.commit()
    print("✓ Database schema created")
    return conn

def load_sample_data():
    """Load realistic sample data."""
    conn = sqlite3.connect(str(DATABASE_PATH))
    cursor = conn.cursor()
    
    # Categories
    categories = [
        ("Electronics", "Computers, phones, and gadgets"),
        ("Clothing", "Apparel, shoes, and accessories"),
        ("Home & Garden", "Furniture, decor, and gardening"),
        ("Sports & Outdoors", "Equipment, gear, and apparel"),
        ("Books & Media", "Books, music, and movies")
    ]
    cursor.executemany("INSERT INTO categories (category_name, description) VALUES (?, ?)", categories)
    print("✓ Created 5 categories")
    
    # Products
    products = [
        (1, "Wireless Headphones", "WH-001", 149.99, 60.00, 100),
        (1, "USB-C Hub", "USB-001", 49.99, 15.00, 150),
        (1, "Phone Screen Protector", "PSP-001", 12.99, 2.50, 500),
        (2, "Cotton T-Shirt", "CT-001", 19.99, 5.00, 200),
        (2, "Jeans", "JN-001", 49.99, 15.00, 150),
        (2, "Running Shoes", "RS-001", 89.99, 30.00, 75),
        (3, "LED Desk Lamp", "DL-001", 39.99, 12.00, 80),
        (3, "Throw Pillow", "TP-001", 24.99, 6.00, 120),
        (4, "Yoga Mat", "YM-001", 34.99, 10.00, 90),
        (4, "Dumbell Set", "DB-SET", 99.99, 35.00, 40),
        (4, "Tent", "TN-001", 129.99, 40.00, 50),
        (4, "Bicycle", "BC-001", 299.99, 120.00, 30),
        (5, "Hardcover Book", "HB-001", 29.99, 10.00, 200),
        (5, "Paperback Novel", "PB-001", 14.99, 4.00, 300),
    ]
    for cat_id, name, sku, price, cost, stock in products:
        cursor.execute(
            "INSERT INTO products (category_id, product_name, sku, price, cost, stock_quantity) VALUES (?, ?, ?, ?, ?, ?)",
            (cat_id, name, sku, price, cost, stock)
        )
    print("✓ Created 14 products")
    
    # Customers
    first_names = ["John", "Jane", "Michael", "Emily", "David", "Sarah", "Robert", "Jessica"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis"]
    
    customers = []
    for i in range(100):
        customers.append((
            f"customer{i}@email.com",
            random.choice(first_names),
            random.choice(last_names),
            f"555-{random.randint(1000, 9999)}",
            "USA",
            random.choice(["CA", "TX", "FL", "NY"]),
            random.choice(["New York", "Los Angeles", "Chicago", "Houston"]),
            f"{random.randint(10000, 99999)}",
            (datetime.now() - timedelta(days=random.randint(1, 365))).date(),
            None,
            0.0,
            0,
            "active"
        ))
    
    cursor.executemany(
        """INSERT INTO customers 
           (email, first_name, last_name, phone, country, state, city, postal_code, 
            signup_date, last_purchase_date, lifetime_value, total_orders, status)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        customers
    )
    print("✓ Created 100 customers")
    
    # Orders
    cursor.execute("SELECT customer_id FROM customers")
    customer_ids = [row[0] for row in cursor.fetchall()]
    
    cursor.execute("SELECT product_id, price FROM products")
    products = [(row[0], row[1]) for row in cursor.fetchall()]
    
    orders = []
    order_items_list = []
    order_id = 1
    
    for _ in range(500):
        customer_id = random.choice(customer_ids)
        order_date = (datetime.now() - timedelta(days=random.randint(1, 365))).date()
        
        num_items = random.randint(1, 3)
        selected_products = random.sample(products, min(num_items, len(products)))
        
        subtotal = sum(price * random.randint(1, 2) for _, price in selected_products)
        tax = round(subtotal * 0.08, 2)
        shipping = 9.99 if subtotal < 50 else 0.0
        discount = round(random.choice([0, subtotal * 0.1, 0]), 2)
        total_amount = subtotal - discount + tax + shipping
        
        orders.append((
            customer_id, order_date, num_items, subtotal, tax, shipping, discount, total_amount, "completed"
        ))
        
        for product_id, price in selected_products:
            qty = random.randint(1, 2)
            order_items_list.append((order_id, product_id, qty, price, price * qty))
        
        order_id += 1
    
    cursor.executemany(
        """INSERT INTO orders 
           (customer_id, order_date, total_items, subtotal, tax, shipping, discount, total_amount, order_status)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        orders
    )
    print(f"✓ Created {len(orders)} orders")
    
    cursor.executemany(
        """INSERT INTO order_items (order_id, product_id, quantity, unit_price, line_total)
           VALUES (?, ?, ?, ?, ?)""",
        order_items_list
    )
    print(f"✓ Created {len(order_items_list)} order items")
    
    conn.commit()
    conn.close()

def show_stats():
    """Display database statistics."""
    conn = sqlite3.connect(str(DATABASE_PATH))
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM categories")
    categories = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM products")
    products = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM customers")
    customers = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM orders")
    orders = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM order_items")
    order_items = cursor.fetchone()[0]
    
    cursor.execute("SELECT SUM(total_amount) FROM orders")
    revenue = cursor.fetchone()[0] or 0
    
    conn.close()
    
    print("\n" + "="*70)
    print("Database Statistics:")
    print(f"  Categories: {categories}")
    print(f"  Products: {products}")
    print(f"  Customers: {customers}")
    print(f"  Orders: {orders}")
    print(f"  Order Items: {order_items}")
    print(f"  Total Revenue: ${revenue:,.2f}")
    print("="*70 + "\n")

if __name__ == "__main__":
    print("\n" + "="*70)
    print("eCommerce Analytics Database - Setup")
    print("="*70 + "\n")
    
    create_database()
    load_sample_data()
    show_stats()
    
    print("✓ Setup complete! Run: python analytics_run_queries.py --sample\n")
