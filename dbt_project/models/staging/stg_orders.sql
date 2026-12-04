select
    order_id,
    customer_id,
    shipping_address_id,
    order_date,
    case lower(trim(status))
        when 'complete' then 'completed'
        else lower(trim(status))
    end                              as status,
    total_amount,
    (order_date > now())             as is_future_dated,
    (total_amount <= 0)              as has_nonpositive_total,
    created_at,
    updated_at
from {{ source('staging', 'orders') }}