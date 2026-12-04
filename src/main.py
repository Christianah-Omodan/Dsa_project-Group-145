from logger import logger
from load import load_full, run_incremental

FULL_TABLES = ["categories", "products"]

INCREMENTAL_TABLES = {
    "orders": "order_id",
    "order_items": "order_item_id",
    "payments": "payment_id",
}

logger.info("===== PIPELINE START =====")

for table in FULL_TABLES:
    load_full(table)

for table, pk in INCREMENTAL_TABLES.items():
    run_incremental(table, pk)

logger.info("===== PIPELINE END =====")
print("Pipeline finished. Check logs/ for details.")


INCREMENTAL_TABLES = {
    "customers": "customer_id",
    "addresses": "address_id",
    "orders": "order_id",
    "order_items": "order_item_id",
    "payments": "payment_id",
}

