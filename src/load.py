from logger import logger


import pandas as pd

from db import engine as source_engine
from warehouse_db import engine as warehouse_engine

tables = [
    "categories",
    "customers",
    "addresses",
    "products",
    "orders",
    "order_items",
    "payments"
]

for table in tables:

    query = f"""
    SELECT *
    FROM shop.{table}
    """

    df = pd.read_sql(query, source_engine)

    df.to_sql(
        table,
        warehouse_engine,
        schema="staging",
        if_exists="replace",
        index=False
    )

    print(f"{table}: {len(df)} rows loaded") 


    logger.info(f"{table}: {len(df)} rows loaded")
print(f"{table}: {len(df)} rows loaded")