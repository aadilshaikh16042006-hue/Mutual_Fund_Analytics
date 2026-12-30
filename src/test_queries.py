
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "data" / "mutual_fund.db"
SQL_PATH = BASE_DIR / "sql" / "analysis_queries.sql"

# Connect to database
connection = sqlite3.connect(DB_PATH)

# Read SQL queries
with open(SQL_PATH, "r", encoding="utf-8") as file:
    sql_code = file.read()

# Separate and execute queries
queries = sql_code.split(";")

for number, query in enumerate(queries, start=1):

    if query.strip() == "":
        continue

    result = connection.execute(query)

    rows = result.fetchall()

    print(f"\nQuery {number}: SUCCESS")
    print("Records returned:", len(rows))
    print("Sample:", rows[:5])

connection.close()

print("\nAll SQL queries executed!")
