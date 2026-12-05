{{ config(
    materialized='incremental',
    unique_key='order_item_id',
    on_schema_change='sync_all_columns'
) }}
with joined as (
    select
        i.order_item_id,
        i.order_id,
        o.customer_id,
        i.product_id,
        (o.order_date at time zone 'Africa/Lagos')::date as order_date,
        o.status                                         as order_status,
        i.quantity,
        i.unit_price,
        i.discount_pct,
        i.has_valid_quantity,
        greatest(i.updated_at, o.updated_at)             as updated_at
    from {{ ref('stg_order_items') }} i
    join {{ ref('stg_orders') }} o on o.order_id = i.order_id
    {% if is_incremental() %}
    where greatest(i.updated_at, o.updated_at) > (select max(updated_at) from {{ this }} where updated_at <= now())
    {% endif %}
)
select
    j.order_item_id,
    j.order_id,
    c.customer_key,
    p.product_key,
    to_char(j.order_date, 'YYYYMMDD')::int                                  as order_date_key,
    j.order_status,
    j.quantity,
    j.unit_price,
    j.discount_pct,
    j.has_valid_quantity,
    round(j.quantity * j.unit_price, 2)                                     as gross_amount,
    round(j.quantity * j.unit_price * j.discount_pct / 100.0, 2)            as discount_amount,
    round(j.quantity * j.unit_price * (1 - j.discount_pct / 100.0), 2)      as net_amount,
    round(j.quantity * p.cost_price, 2)                                     as cost_amount,
    j.updated_at
from joined j
left join {{ ref('dim_customer') }} c on c.customer_id = j.customer_id
left join {{ ref('dim_product') }}  p on p.product_id  = j.product_id