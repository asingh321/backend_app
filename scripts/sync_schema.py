from sqlalchemy import create_engine, inspect, text
from db.database import Base  # import your Base
from db.models import *

# Update your DB URL
DATABASE_URL = "sqlite:///./your_database.db"
engine = create_engine(DATABASE_URL)

def sync_schema():
    inspector = inspect(engine)
    conn = engine.connect()

    for table in Base.metadata.sorted_tables:
        table_name = table.name
        print(f"\n🔍 Checking table: {table_name}")

        # Get existing columns
        existing_columns = [col["name"] for col in inspector.get_columns(table_name)]

        for column in table.columns:
            if column.name not in existing_columns:
                # Get column type (SQLite is lenient, so keep it simple)
                col_type = str(column.type)
                default = ""
                if column.default is not None:
                    default = f" DEFAULT {column.default.arg}"

                alter_sql = f"ALTER TABLE {table_name} ADD COLUMN {column.name} {col_type}{default};"
                print(f"   ➕ Adding column: {column.name} ({col_type})")

                try:
                    conn.execute(text(alter_sql))
                except Exception as e:
                    print(f"   ⚠️ Skipped {column.name}: {e}")

    conn.close()
    print("\n✅ Schema sync complete!")


if __name__ == "__main__":
    sync_schema()
