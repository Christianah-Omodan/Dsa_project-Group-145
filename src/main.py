import sys
import time

from sqlalchemy.exc import OperationalError

from logger import logger
from load import load_full, run_incremental

FULL_TABLES = ["categories", "products"]

INCREMENTAL_TABLES = {
    "customers": "customer_id",
    "addresses": "address_id",
    "orders": "order_id",
    "order_items": "order_item_id",
    "payments": "payment_id",
}


def run_with_retry(func, *args, attempts=3, wait_seconds=5):
    for attempt in range(1, attempts + 1):
        try:
            return func(*args)
        except OperationalError as exc:
            logger.warning(f"Connection problem (attempt {attempt}/{attempts}): {exc.orig}")
            if attempt == attempts:
                raise
            time.sleep(wait_seconds)


def main():
    logger.info("===== PIPELINE START =====")
    try:
        for table in FULL_TABLES:
            run_with_retry(load_full, table)

        for table, pk in INCREMENTAL_TABLES.items():
            run_with_retry(run_incremental, table, pk)

    except Exception as exc:
        logger.error(f"PIPELINE FAILED: {exc}")
        print("Pipeline FAILED. Check logs/ for details.")
        sys.exit(1)

    logger.info("===== PIPELINE END =====")
    print("Pipeline finished. Check logs/ for details.")


if __name__ == "__main__":
    main() 