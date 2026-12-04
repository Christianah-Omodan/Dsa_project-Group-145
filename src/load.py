import pandas as pd
from sqlalchemy import text

from logger import logger
from db import engine as source_engine
from warehouse_db import engine as warehouse_engine

from datetime import datetime, timezone

def write_run_log(table, load_type, started_at, rows_read, rows_loaded, status, error=None):
    try:
        with warehouse_engine.begin() as conn:
            conn.execute(text("""
                INSERT INTO staging.pipeline_run_log
                (table_name, load_type, started_at, finished_at,
                 rows_read, rows_loaded, status, error)
                VALUES (:t, :lt, :s, now(), :rr, :rl, :st, :e)
            """), {"t": table, "lt": load_type, "s": started_at,
                   "rr": rows_read, "rl": rows_loaded, "st": status, "e": error})
    except Exception as exc:
        logger.error(f"could not write run log: {exc}")



# ---------- FULL LOAD (for small tables) ----------

def load_full(table):
    started_at = datetime.now(timezone.utc)
    try:
        df = pd.read_sql(f"SELECT * FROM shop.{table}", source_engine)

        with warehouse_engine.begin() as conn:
            conn.execute(text(f"TRUNCATE staging.{table}"))
            df.to_sql(table, conn, schema="staging", if_exists="append", index=False)

        logger.info(f"{table}: FULL load | read={len(df)} loaded={len(df)}")
        write_run_log(table, "full", started_at, len(df), len(df), "success")
    except Exception as exc:
        logger.error(f"{table}: FULL load FAILED | {exc}")
        write_run_log(table, "full", started_at, 0, 0, "failed", str(exc)[:500])
        raise
    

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


def run_incremental(table, pk, chunksize=1000):
    started_at = datetime.now(timezone.utc)
    rows_read = 0
    rows_loaded = 0
    try:
        since = get_watermark(table)
        logger.info(f"{table}: INCREMENTAL load since {since}")

        if since is None:
            query = text(f"SELECT * FROM shop.{table} ORDER BY updated_at")
            params = {}
        else:
            query = text(f"SELECT * FROM shop.{table} WHERE updated_at >= :since ORDER BY updated_at")
            params = {"since": since}

        newest = None
        with source_engine.connect().execution_options(stream_results=True) as conn:
            for chunk in pd.read_sql(query, conn, params=params, chunksize=chunksize):
                rows_read += len(chunk)
                rows_loaded += upsert_rows(chunk, table, pk)
                chunk_max = chunk["updated_at"].max().to_pydatetime()
                if newest is None or chunk_max > newest:
                    newest = chunk_max

        if newest is not None:
            set_watermark(table, newest)

        logger.info(f"{table}: INCREMENTAL done | read={rows_read} loaded={rows_loaded}")
        write_run_log(table, "incremental", started_at, rows_read, rows_loaded, "success")

    except Exception as exc:
        logger.error(f"{table}: INCREMENTAL FAILED | {exc}")
        write_run_log(table, "incremental", started_at, rows_read, rows_loaded, "failed", str(exc)[:500])
        raise