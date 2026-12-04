with cleaned as (
    select
        customer_id,
        initcap(nullif(trim(first_name), '')) as first_name,
        initcap(nullif(trim(last_name), ''))  as last_name,
        lower(nullif(trim(email), ''))        as email,
        nullif(trim(phone), '')               as phone,
        signup_date,
        coalesce(is_active, false)            as is_active,
        created_at,
        updated_at
    from {{ source('staging', 'customers') }}
)
select
    *,
    (email is not null and count(*) over (partition by email) > 1) as has_duplicate_email
from cleaned