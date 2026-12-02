import pandas as pd
from db import engine

query = """
SELECT COUNT(*)
FROM shop.customers;
"""

df = pd.read_sql(query, engine)

print(df) 



from db import engine
from sqlalchemy import text

with engine.connect() as conn:
    result = conn.execute(
        text("SELECT COUNT(*) FROM shop.customers")
    )

    count = result.scalar()

print("Customer count:", count)
