import pandas as pd

from db import engine as source_engine
from warehouse_db import engine as warehouse_engine

query = """
SELECT *
FROM shop.customers
"""

df = pd.read_sql(query, source_engine)

df.to_sql(
"customers",
warehouse_engine,
schema="staging",
if_exists="replace",
index=False
)

print(f"{len(df)} rows loaded")