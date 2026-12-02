from db import engine
from sqlalchemy import text

tables = [
    "categories",
    "customers",
    "addresses",
    "products",
    "orders",
    "order_items",
    "payments"
]

print("ROW COUNTS")
print("=" * 30)

with engine.connect() as conn:
    for table in tables:
        result = conn.execute(
            text(f"SELECT COUNT(*) FROM shop.{table}")
        )

        count = result.scalar()

        print(f"{table:<15} {count}") 