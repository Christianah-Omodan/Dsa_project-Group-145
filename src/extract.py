from db import engine
from sqlalchemy import text

TABLES = [
    "categories",
    "customers",
    "addresses",
    "products",
    "orders",
    "order_items",
    "payments"
]

def extract_table(table_name):
    with engine.connect() as conn:
        result = conn.execute(
            text(f"SELECT COUNT(*) FROM shop.{table_name}")
        )

        count = result.scalar()

        print(f"{table_name}: {count} rows extracted")


if __name__ == "__main__":
    print("Starting extraction...")

    for table in TABLES:
        extract_table(table)

    print("Extraction complete.") 