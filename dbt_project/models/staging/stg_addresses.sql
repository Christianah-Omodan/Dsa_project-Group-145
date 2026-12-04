select
    address_id,
    customer_id,
    lower(trim(address_type))        as address_type,
    nullif(trim(address_line), '')   as address_line,
    nullif(trim(city), '')           as city,
    nullif(trim(state), '')          as state,
    nullif(trim(country), '')        as country,
    is_default,
    created_at,
    updated_at
from {{ source('staging', 'addresses') }}