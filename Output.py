import ollama
import psycopg2

question = input("Ask a question: ")

# 1. Turn the question into a vector
result = ollama.embed(model="nomic-embed-text", input="search_query: " + question)
vector = str(list(result.embeddings[0]))

# 2. Find the 3 closest tickets
conn = psycopg2.connect("postgresql://postgres:postgres@127.0.0.1:5434/postgres")
cursor = conn.cursor()
cursor.execute(
    """
    SELECT content, embedding <=> %s AS distance
    FROM tickets
    ORDER BY embedding <=> %s
    LIMIT 3
    """,
    (vector, vector),
)
rows = cursor.fetchall()
conn.close()

print("\nClosest tickets:")
for content, distance in rows:
    print(f"{distance:.4f}  {content.splitlines()[0]}")

# 3. Put the tickets and the question into one prompt
context = "\n\n".join(content for content, distance in rows)
prompt = f"""Answer the question using only the tickets below.
If the answer is not in the tickets, say you don't know.

Tickets:
{context}

Question: {question}"""

# 4. Ask the LLM
response = ollama.chat(
    model="llama3.2",
    messages=[{"role": "user", "content": prompt}],
)
print("\nAnswer:")
print(response.message.content)