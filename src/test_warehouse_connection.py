import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
load_dotenv(Path(__file__).parent.parent / ".env")
url = URL.create(
    "postgresql+psycopg2",
    username=os.getenv("WAREHOUSE_DB_USER"),
    password=os.getenv("WAREHOUSE_DB_PASSWORD"),
    host=os.getenv("WAREHOUSE_DB_HOST"),
    port=int(os.getenv("WAREHOUSE_DB_PORT")),
    database=os.getenv("WAREHOUSE_DB_NAME"),
)
engine = create_engine(url)
with engine.connect() as conn:
    n = conn.execute(text("select count(*) from information_schema.tables where table_schema = 'staging'")).scalar()
    print("Connected to warehouse. Tables in staging:", n)
engine.dispose()