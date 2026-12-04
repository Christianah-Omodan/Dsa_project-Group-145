select
    product_id,
    category_id,
    upper(nullif(trim(sku), ''))   as sku,
    nullif(trim(product_name), '') as product_name,
    unit_price,
    cost_price,
    coalesce(is_active, false)     as is_active,
    created_at,
    updated_at
from {{ source('staging', 'products') }}