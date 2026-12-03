import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

print("HOST:", os.getenv("WAREHOUSE_DB_HOST"))
print("PORT:", os.getenv("WAREHOUSE_DB_PORT"))
print("NAME:", os.getenv("WAREHOUSE_DB_NAME"))
print("USER:", os.getenv("WAREHOUSE_DB_USER")) 