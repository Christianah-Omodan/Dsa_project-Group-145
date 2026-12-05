# Warehouse ERD (Star Schema)
## Grain
- **fact_order_items**: one row per order line item (one product on one order).
- **fact_payments**: one row per payment attempt.
The two facts sit at different grains and share conformed dimensions. They are never summed together.
## Design decision
Order-level values (orders.total_amount) and payments are not stored on the item-grain fact, because repeating them on every line would double-count revenue. Revenue is computed from line items (quantity * unit_price * (1 - discount)), and payments live in their own fact at payment grain.
> Confirmed by profiling: only 7 orders disagree with the sum of their line items, so revenue is computed from line items.
## Layers
| Layer | Schema | Built by | Contents |
|---|---|---|---|
| Staging | staging | Python extract/load | Raw copies of the 7 source tables plus load metadata |
| Analytics | analytics | dbt | stg_* views, dimensions, facts |
## ERD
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
## Key choices
- Surrogate keys on dim_customer, dim_product and dim_date.
- Category is folded into dim_product, so top-N-per-category needs no extra join.
- Payment method stays on fact_payments as a low-cardinality attribute.
## Decisions made while building
- **Discount is a percent (0 to 15).** Read as a percent, only 7 orders disagree with their line items; read as a fraction, 1,034 do. Net amount = quantity x unit_price x (1 - discount_pct / 100).
- **Revenue comes from line items**, not from orders.total_amount.
- **Bad data is flagged, not deleted.** has_valid_quantity (5 rows), has_duplicate_email (20 customers), is_successful for payments. Analyses filter on the flags.
- **Surrogate keys** are row_number() over the natural id in each dimension. They stay stable while new ids are higher than existing ones.
- **payment_date_key** uses paid_at when present and created_at otherwise, because failed and pending attempts have no paid_at.
- **Incremental fact:** fact_order_items reloads a line when either the item or its order changed, and ignores future-dated timestamps when computing the high-water mark.
