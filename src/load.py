import pandas as pd
from sqlalchemy import text

from logger import logger
from db import engine as source_engine
from warehouse_db import engine as warehouse_engine


# ---------- FULL LOAD (for small tables) ----------
def load_full(table):
    df = pd.read_sql(f"SELECT * FROM shop.{table}", source_engine)

    with warehouse_engine.begin() as conn:
        conn.execute(text(f"TRUNCATE staging.{table}"))
        df.to_sql(table, conn, schema="staging",
                  if_exists="append", index=False)

    logger.info(f"{table}: FULL load | read={len(df)} loaded={len(df)}")




    # ---------- BOOKMARK (watermark) ----------



def get_watermark(table):
    with warehouse_engine.connect() as conn:
        return conn.execute(
            text("SELECT last_updated_at FROM staging.etl_watermark WHERE table_name = :t"),
            {"t": table},
        ).scalar()


def set_watermark(table, value):
    with warehouse_engine.begin() as conn:
        conn.execute(text("""
            INSERT INTO staging.etl_watermark (table_name, last_updated_at)
            VALUES (:t, :v)
            ON CONFLICT (table_name)
            DO UPDATE SET last_updated_at = :v
        """), {"t": table, "v": value})



        # ---------- UPSERT (insert new, update existing) ----------
def upsert_rows(df, table, pk):
    if df.empty:
        return 0

    cols = list(df.columns)
    col_list = ", ".join(cols)
    updates = ", ".join(f"{c} = EXCLUDED.{c}" for c in cols if c != pk)
    temp = f"temp_{table}"

    with warehouse_engine.begin() as conn:
        df.to_sql(temp, conn, schema="staging",
                  if_exists="replace", index=False)
        conn.execute(text(f"""
            INSERT INTO staging.{table} ({col_list})
            SELECT {col_list} FROM staging.{temp}
            ON CONFLICT ({pk}) DO UPDATE SET {updates}
        """))
        conn.execute(text(f"DROP TABLE staging.{temp}"))

    return len(df)


# ---------- INCREMENTAL LOAD ----------
def run_incremental(table, pk):
    since = get_watermark(table)
    logger.info(f"{table}: INCREMENTAL load since {since}")

    if since is None:
        query = text(f"SELECT * FROM shop.{table}")
        params = {}
    else:
        query = text(f"SELECT * FROM shop.{table} WHERE updated_at >= :since")
        params = {"since": since}

    with source_engine.connect() as conn:
        df = pd.read_sql(query, conn, params=params)

    rows_read = len(df)
    rows_loaded = upsert_rows(df, table, pk)

    if rows_read > 0:
        set_watermark(table, df["updated_at"].max().to_pydatetime())

    logger.info(f"{table}: INCREMENTAL done | read={rows_read} loaded={rows_loaded}")

    