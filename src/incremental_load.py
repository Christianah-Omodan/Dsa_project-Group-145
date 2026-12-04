import time

import pandas as pd
from sqlalchemy import text

from db import engine as source_engine
from warehouse_db import engine as warehouse_engine
from logger import logger

TABLES = [
    "orders",
    "order_items",
    "payments"
]


def get_watermark(table_name):

    query = text("""
        SELECT last_updated_at
        FROM staging._etl_watermark
        WHERE table_name = :table_name
    """)

    with warehouse_engine.connect() as conn:

        result = conn.execute(
            query,
            {"table_name": table_name}
        ).fetchone()

    return result[0] if result else None


def update_watermark(table_name, updated_at):

    query = text("""
        INSERT INTO staging._etl_watermark
        (table_name, last_updated_at, last_run_at)

        VALUES
        (:table_name, :updated_at, NOW())

        ON CONFLICT (table_name)

        DO UPDATE SET
            last_updated_at = EXCLUDED.last_updated_at,
            last_run_at = NOW()
    """)

    with warehouse_engine.begin() as conn:

        conn.execute(
            query,
            {
                "table_name": table_name,
                "updated_at": updated_at
            }
        )

for table in TABLES:

    for attempt in range(3):

        try: 
            break
         except Exception as e:

            logger.error(
                f"{table}: attempt {attempt + 1} failed - {e}"
            )

            print(
                f"{table}: retry {attempt + 1}"
            )

            time.sleep(5)

    watermark = get_watermark(table)

    if watermark:

        query = f"""
        SELECT *
        FROM shop.{table}
        WHERE updated_at > '{watermark}'
        """

    else:

        query = f"""
        SELECT *
        FROM shop.{table}
        """

    df = pd.read_sql(query, source_engine)

    if len(df) > 0:

        df.to_sql(
            table,
            warehouse_engine,
            schema="staging",
            if_exists="append",
            index=False
        )

        update_watermark(
            table,
            df["updated_at"].max()
        )

    logger.info(
        f"{table}: {len(df)} rows loaded"
    )

    print(
        f"{table}: {len(df)} rows loaded"
    )