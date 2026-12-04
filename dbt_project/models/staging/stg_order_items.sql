select
    order_item_id,
    order_id,
    product_id,
    quantity,
    unit_price,
    coalesce(discount_pct, 0)        as discount_pct,
    (quantity > 0)                   as has_valid_quantity,
    created_at,
    updated_at
from {{ source('staging', 'order_items') }}