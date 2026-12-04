select
    row_number() over (order by p.product_id)   as product_key,
    p.product_id,
    p.sku,
    p.product_name,
    p.category_id,
    g.category_name,
    p.unit_price,
    p.cost_price,
    p.is_active
from {{ ref('stg_products') }} p
left join {{ ref('stg_categories') }} g on g.category_id = p.category_id