import os
import re
import ollama
import pandas as pd
import mysql.connector
from dotenv import load_dotenv

from pathlib import Path
load_dotenv(Path(__file__).parent / ".env")


SCHEMA = """
customers(customer_id, name, city, signup_date)
products(product_id, product_name, category, price)
orders(order_id, customer_id, order_date)
order_items(item_id, order_id, product_id, quantity)

Relationships:
orders.customer_id = customers.customer_id
order_items.order_id = orders.order_id
order_items.product_id = products.product_id

Rules:
- The price column exists only in the products table.
- Revenue = products.price * order_items.quantity.
- A customer's spending = total revenue of all their orders.
"""


def make_sql(question):
    prompt = f"""You are a MySQL expert.
Tables:
{SCHEMA}
Write only one MySQL SELECT query, no explanation, for: {question}"""
    reply = ollama.chat(
        model="qwen2.5-coder:3b",
        messages=[{"role": "user", "content": prompt}],
    )
    sql = reply["message"]["content"]
    sql = re.sub(r"```(sql)?", "", sql).strip()
    return sql

def run_sql(sql):
    if not sql.lower().startswith("select"):
        return "Only SELECT queries are allowed."
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password=os.getenv("DB_PASSWORD"),
        database="askmydata_retail",
    )
    df = pd.read_sql(sql, conn)
    conn.close()
    return df

while True:
    question = input("\nAsk a question (type 'exit' to quit): ")
    if question.lower() == "exit":
        break
    sql = make_sql(question)
    print("SQL:", sql)
    try:
        print(run_sql(sql))
    except Exception as e:
        print("Error:", e)
