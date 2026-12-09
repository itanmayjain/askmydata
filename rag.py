import ollama
import chromadb
from pathlib import Path

BASE = Path(__file__).parent
client = chromadb.PersistentClient(path=str(BASE / "chroma_db"))
col = client.get_or_create_collection("business_docs")

def embed(text):
    return ollama.embeddings(model="nomic-embed-text", prompt=text)["embedding"]

def load_docs():
    for f in (BASE / "docs").glob("*.txt"):
        text = f.read_text(encoding="utf-8")
        chunks = [c.strip() for c in text.split("\n\n") if c.strip()]
        for i, c in enumerate(chunks):
            col.upsert(
                ids=[f"{f.name}-{i}"],
                documents=[c],
                embeddings=[embed(c)],
                metadatas=[{"source": f.name}],
            )

def ask(question):
    hits = col.query(query_embeddings=[embed(question)], n_results=2)
    context = "\n".join(hits["documents"][0])
    prompt = f"""Answer only from the context below.
If the answer is not in the context, say "I don't know".

Context:
{context}

Question: {question}"""
    reply = ollama.chat(
        model="qwen2.5-coder:3b",
        messages=[{"role": "user", "content": prompt}],
    )
    return reply["message"]["content"]

load_docs()
while True:
    q = input("\nAsk a policy question (type 'exit' to quit): ")
    if q.lower() == "exit":
        break
    print(ask(q))
