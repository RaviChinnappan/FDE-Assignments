from pathlib import Path
from database import get_connection

DATA_DIR = Path(__file__).parent / "data"

SCHEMA_FILE = DATA_DIR / "schema.sql"
SEED_FILE = DATA_DIR / "seed.sql"


def seed_database():
    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                SCHEMA_FILE.read_text(encoding="utf-8")
            )

            cursor.execute(
                SEED_FILE.read_text(encoding="utf-8")
            )

            cursor.execute("SELECT COUNT(*) FROM expenses")

            count = cursor.fetchone()[0]

            print(f"Database seeded successfully. Total records: {count}")


if __name__ == "__main__":
    seed_database()