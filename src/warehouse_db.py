import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine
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