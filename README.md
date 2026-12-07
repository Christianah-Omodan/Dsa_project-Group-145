# Retail Data Platform

A pipeline from a PostgreSQL source (Supabase, schema `shop`) into a warehouse, transformed with dbt into a star schema.

## Approach

Extract and load is done in **Python** (pandas and SQLAlchemy). This gives direct control over watermarks, chunked reads, retries and logging.

## Architecture


```
Source DB (Supabase PostgreSQL, schema: shop, read-only)
        |
        |  Python extract and load (full + incremental on updated_at)
        v
Warehouse: staging schema (raw copies of the source tables)
        |
        |  dbt (staging models -> marts)
        v
Warehouse: analytics schema (star schema: facts and dimensions)
        |
        v
SQL analysis (5 business questions)
```



1. Source DB (`shop` schema, read-only)
2. Python extract and load (full and incremental on `updated_at`) into the warehouse `staging` schema
3. dbt transforms staging into the `analytics` schema (star schema)
4. SQL analysis on the analytics tables

## Warehouse ERD

Grain: `fact_order_items` has one row per order line item, and `fact_payments` has one row per payment attempt. Full notes and the design decision are in `docs/warehouse_erd.md`.

```mermaid
erDiagram
    DIM_CUSTOMER ||--o{ FACT_ORDER_ITEMS : "customer_key"
    DIM_PRODUCT  ||--o{ FACT_ORDER_ITEMS : "product_key"
    DIM_DATE     ||--o{ FACT_ORDER_ITEMS : "order_date_key"
    DIM_CUSTOMER ||--o{ FACT_PAYMENTS    : "customer_key"
    DIM_DATE     ||--o{ FACT_PAYMENTS    : "payment_date_key"
    DIM_CUSTOMER {
        int customer_key PK
        bigint customer_id "natural key"
        text full_name
        text email
        text phone
        date signup_date
        boolean is_active
        boolean has_duplicate_email
        text city
        text state
        text region "from seed state_region"
        text country
    }
    DIM_PRODUCT {
        int product_key PK
        bigint product_id "natural key"
        text sku
        text product_name
        int category_id
        text category_name
        numeric unit_price
        numeric cost_price
        boolean is_active
    }
    DIM_DATE {
        int date_key PK "yyyymmdd"
        date full_date
        int year
        int quarter
        int month
        text month_name
        int day_of_week
        boolean is_weekend
    }
    FACT_ORDER_ITEMS {
        bigint order_item_id PK
        bigint order_id "degenerate dim"
        int customer_key FK
        int product_key FK
        int order_date_key FK
        text order_status
        int quantity
        numeric unit_price
        numeric discount_pct
        boolean has_valid_quantity
        numeric gross_amount
        numeric discount_amount
        numeric net_amount
        numeric cost_amount
        timestamptz updated_at
    }
    FACT_PAYMENTS {
        bigint payment_id PK
        bigint order_id
        int customer_key FK
        int payment_date_key FK
        text payment_method
        text payment_status
        boolean is_successful
        numeric amount
        text transaction_ref
        timestamptz updated_at
    }
```

## Setup

1. Install Python 3.12 and PostgreSQL, then create an empty database called `retail_dw`.
2. Create the virtual environment and install the packages:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install dbt-postgres
```

**Notes:**

- Use Python 3.12. Newer versions (3.15) are not supported by dbt yet.
- If `psql` is not installed, open `sql/warehouse_ddl.sql` in pgAdmin's Query Tool and run it there.

3. Copy `.env.example` to `.env` and fill in the source and warehouse values. Never commit `.env`.

```powershell
Copy-Item .env.example .env
```

4. Create the warehouse tables. Use the host, port and user from your own `.env`:

```powershell
psql -h localhost -p 5432 -U postgres -d retail_dw -f sql/warehouse_ddl.sql
```

## How to run

1. Load the source data into staging (full and incremental loads):

```powershell
python src\main.py
```

2. Load the `.env` values into the terminal, because dbt does not read `.env` by itself:

```powershell
Get-Content .env | ForEach-Object { if ($_ -match '^\s*([^#=\s][^=]*)=(.*)$') { [Environment]::SetEnvironmentVariable($matches[1].Trim(), $matches[2].Trim(), 'Process') } }
```

3. Build and test the star schema:

```powershell
cd dbt_project
dbt seed --profiles-dir .
dbt run --profiles-dir .
dbt test --profiles-dir .
```

4. Run the five analysis queries in `sql/analysis_queries.sql` against the `analytics` schema.

## dbt lineage

![dbt lineage graph](docs/screenshots/lineage.png)

## Reliability

- Full loads for small tables (`categories`, `products`) and incremental loads on `updated_at` for the rest.
- `order_items`, the largest table, is read in chunks of 1,000 rows.
- Re-runs never create duplicates, because rows are upserted on the primary key.
- A bookmark per table is stored in `staging.etl_watermark` and saved only after a successful load.
- Failed connections are retried 3 times, 5 seconds apart.
- Every run is recorded in `logs/pipeline.log` and in `staging.pipeline_run_log`.
- A failed run and its recovery are documented in `docs/failure_demo.md`.

## Data quality

Problems found in the source and how each one is handled are in `docs/data_quality.md`.

## Project structure

```
src/             Python extract and load (main.py is the entry point)
sql/             warehouse_ddl.sql and analysis_queries.sql
dbt_project/     dbt models (staging and marts), seed and tests
docs/            ERD, data quality report, failure demo, screenshots
logs/            run logs (git-ignored)
```



## dbt tests

All 42 dbt tests pass.

![dbt tests passed](docs/screenshots/dbt_tests_passed.png)





## Team contributions
Retail Data Platform - Group 145

Submitted by: Omodan Oluwakemisola Christianah.


| Name | Contribution |
|------|--------------|
| Omodan Oluwakemisola Christianah | Project setup, connection to the source, data exploration. Full-load extract and load into staging (Python). Incremental loading, chunked reads, logging, run records, retries, failure demo. SQL analysis (5 queries) and Data Quality Report. README, fresh-clone test, demo preparation. |
| Philip Moses Udofia | Warehouse model and ERD, staging and production tables. dbt sources, staging models, dimensions. Fact tables, incremental model, tests. |
