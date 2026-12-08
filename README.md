# AskMyData - AI Business Analyst Assistant

Ask business questions in plain English and get answers from a MySQL database.

## How it works
1. User asks a question (e.g. "Which city has the most customers?")
2. A local AI model (Ollama) converts it into a SQL query
3. The query runs on MySQL (askmydata_retail database)
4. The answer is shown as a table

## Tech Stack
Python, MySQL, Ollama (qwen2.5-coder), pandas

## Safety
Only SELECT queries are allowed, so the AI cannot change or delete data.

## Cost
Zero. All tools are free and run locally.

## Coming soon
RAG, Power BI dashboard, n8n automation