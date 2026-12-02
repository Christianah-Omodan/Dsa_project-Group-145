from sqlalchemy import create_engine
from config import *

engine = create_engine(
    f"postgresql+psycopg2://{SOURCE_DB_USER}:{SOURCE_DB_PASSWORD}@{SOURCE_DB_HOST}:{SOURCE_DB_PORT}/{SOURCE_DB_NAME}"
)