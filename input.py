import ollama
import psycopg2

# 1. Read the file
text = open("Tickets.txt").read()

# 2. Split it into chunks (one ticket = one chunk)
tickets = text.strip().split("\n\n")
print(f"Found {len(tickets)} tickets")

# 3. Connect to PostgreSQL
conn = psycopg2.connect("postgresql://postgres:postgres@127.0.0.1:5434/postgres")
conn.autocommit = True
cursor = conn.cursor()

# 4. Create a table that can store vectors
cursor.execute("CREATE EXTENSION IF NOT EXISTS vector")
cursor.execute("DROP TABLE IF EXISTS tickets")
cursor.execute("""
    CREATE TABLE tickets (
        id SERIAL PRIMARY KEY,
        content TEXT,
        embedding VECTOR(768)
    )
""")

# 5. Turn each ticket into a vector and store it
for ticket in tickets:
    result = ollama.embed(model="nomic-embed-text", input="search_document: " + ticket)
    vector = list(result.embeddings[0])

    cursor.execute(
        "INSERT INTO tickets (content, embedding) VALUES (%s, %s)",
        (ticket, str(vector)),
    )
    print(f"Stored {ticket.splitlines()[0]} {vector[:3]}")

conn.close()