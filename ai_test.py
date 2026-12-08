import ollama

reply = ollama.chat(
    model="qwen2.5-coder:3b",
    messages=[{"role": "user", "content": "Write a SQL query to count rows in customers"}],
)
print(reply["message"]["content"])
