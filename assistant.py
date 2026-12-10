import os
import re
import warnings
from pathlib import Path

import chromadb
import mysql.connector
import ollama
import pandas as pd
from dotenv import load_dotenv

warnings.filterwarnings("ignore")
BASE = Path(__file__).parent
load_dotenv(BASE / ".env")

MODEL = "qwen2.5-coder:3b"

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

DOCS_WORDS = ["return", "refund", "shipping", "delivery", "warranty", "policy", "packaging"]

client = chromadb.PersistentClient(path=str(BASE / "chroma_db"))
col = client.get_or_create_collection("business_docs")


def chat(prompt):
    reply = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0},
    )
    return reply["message"]["content"]


def embed(text):
    return ollama.embeddings(model="nomic-embed-text", prompt=text)["embedding"]


def load_docs():
    for f in (BASE / "docs").glob("*.txt"):
        chunks = [c.strip() for c in f.read_text(encoding="utf-8").split("\n\n") if c.strip()]
        for i, c in enumerate(chunks):
            col.upsert(
                ids=[f"{f.name}-{i}"],
                documents=[c],
                embeddings=[embed(c)],
                metadatas=[{"source": f.name}],
            )


def route(question):
    q = question.lower()
    if any(word in q for word in DOCS_WORDS):
        return "DOCS"
    return "SQL"


def make_sql(question):
    prompt = f"""You are a MySQL expert.
Tables:
{SCHEMA}
Write only one MySQL SELECT query, no explanation, for: {question}"""
    return re.sub(r"```(sql)?", "", chat(prompt)).strip()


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


def answer_docs(question):
    hits = col.query(query_embeddings=[embed(question)], n_results=2)
    context = "\n".join(hits["documents"][0])
    prompt = f"""Answer only from the context below.
Read carefully and use the exact facts in the context. Do not guess.
Answer in one short sentence.
If the answer is not in the context, say "I don't know".

Context:
{context}

Question: {question}"""
    return chat(prompt)


load_docs()
while True:
    question = input("\nAsk a question (type 'exit' to quit): ")
    if question.lower() == "exit":
        break
    source = route(question)
    print("Source:", source)
    try:
        if source == "SQL":
            sql = make_sql(question)
            print("SQL:", sql)
            print(run_sql(sql))
        else:
            print(answer_docs(question))
    except Exception as e:
        print("Error:", e)
