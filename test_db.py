import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

db_url = os.getenv("DATABASE_URL")

with psycopg.connect(db_url) as conn:
    rows = conn.execute("SELECT code, name , stock FROM products").fetchall()

for row in rows:
    print(row)