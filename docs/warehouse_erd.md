# Warehouse ERD (Star Schema)
## Grain
- **fact_order_items**: one row per order line item (one product on one order).
- **fact_payments**: one row per payment attempt.
The two facts sit at different grains and share conformed dimensions. They are never summed together.
## Design decision
Order-level values (orders.total_amount) and payments are not stored on the item-grain fact, because repeating them on every line would double-count revenue. Revenue is computed from line items (quantity * unit_price * (1 - discount)), and payments live in their own fact at payment grain.
> To confirm after profiling: does orders.total_amount match the sum of line items?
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
        text city
        text state
        text region "from seed"
        text country
    }
    DIM_PRODUCT {
        int product_key PK
        bigint product_id "natural key"
        text sku
        text product_name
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
        numeric amount
        text transaction_ref
    }
```
## Key choices
- Surrogate keys on dim_customer, dim_product and dim_date.
- Category is folded into dim_product, so top-N-per-category needs no extra join.
- Payment method stays on fact_payments as a low-cardinality attribute.
