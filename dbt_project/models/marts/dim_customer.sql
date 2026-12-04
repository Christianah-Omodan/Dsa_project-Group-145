with customers as (
    select * from {{ ref('stg_customers') }}
),
default_address as (
    select customer_id, city, state, country
    from {{ ref('stg_addresses') }}
    where is_default
),
regions as (
    select * from {{ ref('state_region') }}
)
select
    row_number() over (order by c.customer_id)  as customer_key,
    c.customer_id,
    concat_ws(' ', c.first_name, c.last_name)   as full_name,
    c.email,
    c.phone,
    c.signup_date,
    c.is_active,
    c.has_duplicate_email,
    a.city,
    a.state,
    r.region,
    a.country
from customers c
left join default_address a on a.customer_id = c.customer_id
left join regions r on r.state = a.state