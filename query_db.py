import sqlite3
from pathlib import Path

# Define the database path
db_path = Path(__file__).resolve().parent / "pipeline.db"

# Check database availability
if not db_path.is_file():
    raise FileNotFoundError("Run the pipeline first.")

# Connect to the database
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    # Display record counts and samples
    for table in ("organisations", "people", "relationships"):

        count = cursor.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        samples = cursor.execute(
            f"SELECT * FROM {table} LIMIT 3"
        ).fetchall()

        print(f"\n{table}:")
        print("Count:", count)
        print("Samples:", samples)

finally:
    # Close the database connection
    conn.close()
