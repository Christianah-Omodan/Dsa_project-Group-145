select
    p.payment_id,
    p.order_id,
    c.customer_key,
    to_char((coalesce(p.paid_at, p.created_at) at time zone 'Africa/Lagos')::date, 'YYYYMMDD')::int as payment_date_key,
    p.payment_method,
    p.payment_status,
    (p.payment_status = 'successful') as is_successful,
    p.amount,
    p.transaction_ref,
    p.updated_at
from {{ ref('stg_payments') }} p
join {{ ref('stg_orders') }} o on o.order_id = p.order_id
left join {{ ref('dim_customer') }} c on c.customer_id = o.customer_id