import os
import random
from datetime import date, timedelta
import mysql.connector
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).parent / ".env")
random.seed(42)

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=os.getenv("DB_PASSWORD"),
    database="askmydata_retail",
)
cur = conn.cursor()

cur.execute("SELECT COUNT(*) FROM customers")
if cur.fetchone()[0] > 10:
    print("Data already added. Stopping so nothing is duplicated.")
    raise SystemExit

first = ["Aarav", "Vivaan", "Aditya", "Ishaan", "Kabir", "Rohan", "Arjun", "Neha",
         "Priya", "Sneha", "Ananya", "Diya", "Kavya", "Meera", "Riya", "Tanvi"]
last = ["Sharma", "Verma", "Patel", "Shah", "Iyer", "Nair", "Mehta", "Singh",
        "Gupta", "Reddy", "Joshi", "Kulkarni"]
cities = ["Mumbai", "Delhi", "Pune", "Bengaluru", "Chennai", "Hyderabad", "Kolkata", "Ahmedabad"]

customers = []
for _ in range(100):
    name = f"{random.choice(first)} {random.choice(last)}"
    city = random.choice(cities)
    signup = date(2024, 1, 1) + timedelta(days=random.randint(0, 400))
    customers.append((name, city, signup))
cur.executemany(
    "INSERT INTO customers (name, city, signup_date) VALUES (%s, %s, %s)", customers
)

products = [
    ("Smartphone", "Electronics", 18000), ("Tablet", "Electronics", 22000),
    ("Smartwatch", "Electronics", 6500), ("Bluetooth Speaker", "Electronics", 2800),
    ("Power Bank", "Electronics", 1500), ("T-Shirt", "Fashion", 700),
    ("Jeans", "Fashion", 1800), ("Jacket", "Fashion", 3500),
    ("Sneakers", "Fashion", 2900), ("Handbag", "Fashion", 2200),
    ("Mixer Grinder", "Home", 3200), ("Air Fryer", "Home", 5500),
    ("Bedsheet Set", "Home", 1400), ("Wall Clock", "Home", 650),
    ("Table Lamp", "Home", 900), ("Notebook Pack", "Stationery", 250),
    ("Pen Set", "Stationery", 180), ("Desk Organizer", "Stationery", 480),
    ("Yoga Mat", "Sports", 950), ("Football", "Sports", 1100),
]
cur.executemany(
    "INSERT INTO products (product_name, category, price) VALUES (%s, %s, %s)", products
)

cur.execute("SELECT customer_id FROM customers")
cust_ids = [r[0] for r in cur.fetchall()]
cur.execute("SELECT product_id FROM products")
prod_ids = [r[0] for r in cur.fetchall()]

for _ in range(600):
    order_date = date(2025, 1, 1) + timedelta(days=random.randint(0, 330))
    cur.execute(
        "INSERT INTO orders (customer_id, order_date) VALUES (%s, %s)",
        (random.choice(cust_ids), order_date),
    )
    order_id = cur.lastrowid
    for pid in random.sample(prod_ids, random.randint(1, 3)):
        cur.execute(
            "INSERT INTO order_items (order_id, product_id, quantity) VALUES (%s, %s, %s)",
            (order_id, pid, random.randint(1, 3)),
        )

conn.commit()
conn.close()
print("Done: 100 customers, 20 products, 600 orders added.")
