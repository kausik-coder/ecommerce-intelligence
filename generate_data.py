import pandas as pd
import numpy as np
from faker import Faker
from db_connect import get_connection
import random

fake = Faker()
np.random.seed(42)
random.seed(42)

conn = get_connection()
cursor = conn.cursor()

cursor.execute("DROP TABLE IF EXISTS orders")
cursor.execute("DROP TABLE IF EXISTS products")
cursor.execute("DROP TABLE IF EXISTS customers")

cursor.execute("""
CREATE TABLE customers (
    customer_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100),
    email VARCHAR(100),
    region VARCHAR(50),
    signup_date DATE
)
""")

cursor.execute("""
CREATE TABLE products (
    product_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100),
    category VARCHAR(50),
    price DECIMAL(10,2)
)
""")

cursor.execute("""
CREATE TABLE orders (
    order_id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id INT,
    product_id INT,
    order_date DATE,
    quantity INT,
    amount DECIMAL(10,2),
    status VARCHAR(20),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
)
""")

regions = ["North", "South", "East", "West", "Central"]
for _ in range(200):
    cursor.execute(
        "INSERT INTO customers (name, email, region, signup_date) VALUES (%s, %s, %s, %s)",
        (fake.name(), fake.email(), random.choice(regions),
         fake.date_between(start_date="-2y", end_date="today")))

products = [
    ("Laptop", "Electronics", 55000),
    ("Smartphone", "Electronics", 22000),
    ("T-Shirt", "Clothing", 499),
    ("Jeans", "Clothing", 1299),
    ("Python Book", "Books", 599),
    ("Data Science Book", "Books", 799),
    ("Desk Lamp", "Home", 899),
    ("Chair", "Home", 4500),
    ("Cricket Bat", "Sports", 1200),
    ("Football", "Sports", 650),
]
for name, cat, price in products:
    cursor.execute(
        "INSERT INTO products (name, category, price) VALUES (%s, %s, %s)",
        (name, cat, price))

statuses = ["Completed", "Completed", "Completed", "Returned", "Cancelled"]
for _ in range(1000):
    cust_id = random.randint(1, 200)
    prod_id = random.randint(1, 10)
    qty = random.randint(1, 5)
    order_date = fake.date_between(start_date="-1y", end_date="today")
    cursor.execute("SELECT price FROM products WHERE product_id = %s", (prod_id,))
    price = cursor.fetchone()[0]
    amount = float(price) * qty
    cursor.execute(
        "INSERT INTO orders (customer_id, product_id, order_date, quantity, amount, status) VALUES (%s, %s, %s, %s, %s, %s)",
        (cust_id, prod_id, order_date, qty, amount, random.choice(statuses)))

conn.commit()
cursor.close()
conn.close()
print("Data generated and loaded into MySQL successfully!")