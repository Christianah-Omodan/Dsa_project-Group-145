# Retail Data Platform
A pipeline from a PostgreSQL source (Supabase, schema shop) into a warehouse, transformed with dbt into a star schema.
## Approach
Extract and load is done in Python (pandas and SQLAlchemy). This gives direct control over watermarks, chunked reads, retries and logging.
## Architecture
1. Source DB (shop schema, read-only)
2. Python extract and load (full and incremental on updated_at) into the warehouse staging schema
3. dbt transforms staging into the analytics schema (star schema)
4. SQL analysis on the analytics tables
## Warehouse ERD
Grain: fact_order_items has one row per order line item, and fact_payments has one row per payment attempt. Full notes and the design decision are in docs/warehouse_erd.md.```mermaid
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

    python -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    Copy-Item .env.example .env

Create the warehouse tables (WSL):

    psql -h localhost -p 5433 -U dw_user -d retail_dw -f sql/warehouse_ddl.sql

## How to run

To be completed once the extract and load scripts exist.

