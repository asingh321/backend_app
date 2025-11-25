from sqlalchemy import text
from db.database import engine

def add_missing_columns():
    with engine.connect() as conn:
        try:
            conn.execute(text("ALTER TABLE users ADD COLUMN bank_verified BOOLEAN DEFAULT 0"))
            print("Column 'bank_verified' added successfully.")
        except Exception as e:
            print(f"Skipping: {e}")

if __name__ == "__main__":
    add_missing_columns()
